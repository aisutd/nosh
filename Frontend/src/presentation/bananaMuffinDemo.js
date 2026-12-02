// Scripted presentation responses, enabled only in presentation mode.
export const demoRecipe = `Recipe Name: Blue Blueberry Muffins
Yield: 12 muffins
Ingredients:
- 2 teaspoons baking powder
- 1/2 cup blueberry pie filling
- 1 cup fresh or frozen blueberries
Steps:
1. Preheat the oven to 375 degrees Fahrenheit.
2. Line the muffin tin with paper liners.
`;

export function bananaMuffinReply(message, { step = -1 } = {}) {
  const command = message.toLowerCase()
    .replace(/[^a-z0-9\s]/g, '')
    .replace(/\s+/g, ' ')
    .trim();

  if (/^(start cooking|start|begin cooking)$/.test(command)) {
    return {
      answer: "Let's make Blue Blueberry Muffins. First, preheat the oven to 375 degrees Fahrenheit.",
      step: 0,
    };
  }

  if (/baking soda|baking powder/.test(command)) {
    return {
      answer: command.includes("baking soda")
        ? "This recipe uses baking powder, not baking soda. You need two teaspoons for twelve muffins."
        : "You need two teaspoons of baking powder for twelve muffins.",
      step,
    };
  }

  if (command.includes('blueberr')) {
    return {
      answer: "You need one cup of fresh or frozen blueberries, plus half a cup of blueberry pie filling.",
      step,
    };
  }

  if (/oven|preheat|bake|baking time/.test(command)) {
    return {
      answer: "Preheat the oven to 375 degrees Fahrenheit. Bake the muffins for 25 to 30 minutes.",
      step,
    };
  }

  if (/^(next|next step|continue)$/.test(command)) {
    return {
      answer: "Next, line the muffin tin with paper liners. This scripted demo covers only the first two steps.",
      step: 1,
    };
  }

  if (/^(repeat|repeat step|current step|previous|previous step|back)$/.test(command)) {
    const current = /^(previous|previous step|back)$/.test(command)
      ? 0 : Math.max(0, Math.min(step, 1));

    return {
      answer: current === 0
        ? "Preheat the oven to 375 degrees Fahrenheit."
        : "Line the muffin tin with paper liners.",
      step: current,
    };
  }

  return {
    answer: "Try saying start cooking, asking how much baking powder you need, or asking how long to bake the muffins.",
    step,
  };
}