"""Browser transcripts use the same RAG and grounded Q&A as desktop cooking.

State is supplied per turn, never stored in process globals or shared across users.
Recipe text supplied by the browser is untrusted context, not an approval record.
"""
from security import get_optional_user
from personalization import memory_context
from demo_config import DEMO_INGREDIENTS, is_demo_account

import logging
import re
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel, Field

router = APIRouter(prefix="/voice", tags=["voice"])


class VoiceExchange(BaseModel):
    question: str = Field(max_length=2000)
    answer: str = Field(max_length=2000)


class VoiceTurn(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    ingredients: list[Annotated[str, Field(max_length=200)]] = Field(default_factory=list, max_length=100)
    recipe: str = Field(default="", max_length=30000)
    step: int = Field(default=-1, ge=-1, le=500)
    history: list[VoiceExchange] = Field(default_factory=list, max_length=4)


def recipe_steps(recipe):
    """Only numbered directions after a steps/instructions heading are navigable."""
    section = re.split(r"(?im)^\s*(?:#+\s*)?(?:\*\*)?(?:steps|instructions|directions|method)(?:\*\*)?\s*:?\s*$", recipe)
    if len(section) < 2:
        return []
    steps = []
    for line in section[1].splitlines():
        match = re.match(r"^\s*(?:\*\*)?(?:Step\s+)?\d+[.):]\s*(.+)", line, re.I)
        if match:
            steps.append(match.group(1).strip())
        elif steps and line.strip() and not line.lstrip().startswith(('#', '**')):
            steps[-1] += ' ' + line.strip()
        elif steps and line.strip():
            break
    return steps


def handle_turn(turn, personalization=None):
    command = turn.message.lower().strip().rstrip('.!?')
    steps = recipe_steps(turn.recipe)
    step = min(turn.step, len(steps) - 1)
    navigation = command in {'next', 'next step', 'continue', 'repeat', 'repeat step', 'previous', 'previous step', 'back', 'start cooking', 'current step'}
    target = re.fullmatch(r'(?:go to )?step (\d+|one|two|three|four|five|six|seven|eight|nine|ten)', command)
    if navigation or target:
        if not steps:
            return {'answer': 'Choose a recipe with numbered instructions first.', 'step': -1}
        if target:
            number = target[1]
            words = ('one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten')
            desired = int(number) - 1 if number.isdecimal() else words.index(number)
        elif command in {'next', 'next step', 'continue'}:
            desired = step + 1
        elif command in {'previous', 'previous step', 'back'}:
            desired = max(0, step - 1)
        elif command == 'start cooking':
            desired = 0
        else:
            desired = max(0, step)
        if not 0 <= desired < len(steps):
            return {'answer': f'This recipe has {len(steps)} steps. You are at step {step + 1}.', 'step': step}
        return {'answer': f'Step {desired + 1}. {steps[desired]}', 'step': desired}
    if command in {'what can i cook', 'generate recipe', 'find a recipe', 'make a recipe'}:
        if not any(item.strip() for item in turn.ingredients):
            return {'answer': 'Add ingredients to your pantry first.', 'step': step}
        from nosh_pipeline import run_nosh
        result = run_nosh(turn.ingredients, user_query='', personalization=personalization)
        generated = result.get('recipe') if result.get('status') == 'ok' else None
        return {'answer': generated or result['message'], 'recipe': generated or turn.recipe, 'step': -1 if generated else step}
    if not turn.recipe:
        return {'answer': 'Add pantry ingredients and say “What can I cook?”, or open a recipe to ask cooking questions.', 'step': step}
    from llm.recipe_chat import answer_question, judge_answer
    from llm.nosh_generation import judge_passed
    context = {'approved_recipe': turn.recipe, 'source_context': turn.recipe, 'available_ingredients': turn.ingredients, 'personalization': personalization or {}}
    history = [exchange.model_dump() for exchange in turn.history]
    decision = answer_question(context, turn.message, history)
    if decision and (decision['status'] != 'answered' or judge_passed(judge_answer(context, turn.message, history, decision['answer']))):
        return {'answer': decision['answer'], 'step': step}
    return {'answer': 'I could not verify an answer from this recipe. Please try a more specific cooking question.', 'step': step}


@router.post('/turn')
async def voice_turn(turn: VoiceTurn, current_user: dict | None = Depends(get_optional_user)):
    if not turn.message.strip():
        raise HTTPException(400, 'Say or type a cooking question.')
    if current_user is not None:
        ingredients = (
            DEMO_INGREDIENTS
            if is_demo_account(current_user)
            else current_user.get("ingredients", [])
        )
        turn = turn.model_copy(update={"ingredients": ingredients})
    try:
        return await run_in_threadpool(handle_turn, turn, memory_context(current_user))
    except Exception as exc:
        logging.getLogger(__name__).exception('Voice turn failed')
        raise HTTPException(503, 'NOSH could not respond. Check the recipe service and try again.') from exc


# Mobile recording and cooking-session compatibility endpoints.
import os

import httpx
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from security import get_current_user
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel, Field

MAX_AUDIO_BYTES = 10 * 1024 * 1024


@router.post("/transcribe")
async def transcribe_voice(
    audio: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    api_key = os.getenv("DEEPGRAM_API_KEY")
    if not api_key:
        raise HTTPException(status_code=503, detail="Speech recognition is not configured.")

    data = await audio.read(MAX_AUDIO_BYTES + 1)
    if len(data) > MAX_AUDIO_BYTES:
        raise HTTPException(status_code=413, detail="Audio must be 10 MB or smaller.")
    if not data:
        raise HTTPException(status_code=400, detail="The audio recording is empty.")

    try:
        async with httpx.AsyncClient(timeout=45) as client:
            response = await client.post(
                "https://api.deepgram.com/v1/listen",
                params={"model": "nova-3", "smart_format": "true"},
                headers={
                    "Authorization": f"Token {api_key}",
                    "Content-Type": audio.content_type or "audio/mp4",
                },
                content=data,
            )
            response.raise_for_status()
            result = response.json()
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail="Speech transcription failed.") from exc
    finally:
        await audio.close()

    transcript = (
        result.get("results", {})
        .get("channels", [{}])[0]
        .get("alternatives", [{}])[0]
        .get("transcript", "")
        .strip()
    )

    return {"transcript": transcript}