import VoiceAgent from '../components/VoiceAgent.jsx';
import { bananaMuffinReply, demoRecipe } from './bananaMuffinDemo';

export default function BananaMuffinPresentation() {
  return (
    <main className="page">
      <h1>Blue Blueberry Muffins</h1>
      <p><strong>Presentation demo — scripted responses</strong></p>
      <p>Start a conversation, then try these questions.</p>

      <ol>
        <li>Start cooking.</li>
        <li>How much baking powder do you need?</li>
        <li>How long do I need to put it in the oven for?</li>
      </ol>

      <VoiceAgent
        recipe={demoRecipe}
        presentationReply={bananaMuffinReply}
      />
    </main>
  );
}