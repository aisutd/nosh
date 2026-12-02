// Scripted presentation responses. This module is loaded only in presentation mode.
export const demoRecipe = 'Recipe Name: Moist Banana Muffins\nSteps:\n1. Start cracking the egg.';

export function bananaMuffinReply(message, { step = -1 } = {}) {
  const command = message.toLowerCase().replace(/[^a-z0-9\s]/g, '').replace(/\s+/g, ' ').trim();
  if (/^(start cooking|start|begin cooking)$/.test(command)) {
    return { answer: 'Start cracking the egg.', step: 0 };
  }
  if (command.includes('baking soda')) {
    return { answer: 'For five muffins, you need three quarters of a teaspoon of baking soda.', step };
  }
  if (/oven|preheat|bake|baking time/.test(command)) {
    return { answer: 'Preheat the oven to 450 degrees Fahrenheit, then place the muffins in the oven for 15 minutes.', step };
  }
  if (/^(repeat|repeat step|current step|previous step|next step)$/.test(command)) {
    return { answer: 'Start cracking the egg.', step: 0 };
  }
  return {
    answer: 'For this presentation, say start cooking, ask how much baking soda you need, or ask how long the muffins go in the oven.',
    step,
  };
}
