import { API, authHeaders } from '../lib/api';
import { useEffect, useRef, useState } from "react";
import { notifyDemo, demoStatus } from "../lib/demo";
import { DEMO_INGREDIENTS, DEMO_QUERY } from "../lib/demoAccount";

export default function GenerateRecipe({ ingredients, onOptions, demoAccount }) {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const activeRequest = useRef(null);
  const searchIngredients = demoAccount ? DEMO_INGREDIENTS : ingredients;
  const searchQuery = demoAccount ? DEMO_QUERY : "";

  useEffect(() => () => activeRequest.current?.abort(), []);

  async function generate(event) {
    event.preventDefault();
    if (activeRequest.current || searchIngredients.length === 0) return;
    notifyDemo("rag");
    demoStatus("Recipes", "loading", "Finding matching recipes");
    const controller = new AbortController();
    activeRequest.current = controller;
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const response = await fetch(`${API}/recipes/options`, {
        method: "POST",
        headers: { "Content-Type": "application/json", ...authHeaders() },
        body: JSON.stringify({ ingredients: searchIngredients, user_query: searchQuery }),
        signal: controller.signal,
      });
      const data = await response.json().catch(() => null);
      if (!response.ok) {
        const detail = data?.detail;
        throw new Error(typeof detail === "string" ? detail : "Could not generate a recipe. Please try again.");
      }
      if (!data?.status) throw new Error("The server returned an unexpected recipe response.");

      // Put the blueberry muffin first for the demo account.
      if (demoAccount && Array.isArray(data.recipes)) {
        const isDemoRecipe = recipe =>
          String(recipe.title ?? recipe.recipe_name ?? "")
            .trim()
            .toLowerCase() === "blue blueberry muffins";

        data.recipes = [
          ...data.recipes.filter(isDemoRecipe),
          ...data.recipes.filter(recipe => !isDemoRecipe(recipe)),
        ];
      }

      demoStatus("Recipes", "success");
      onOptions(data, { ingredients: [...searchIngredients], user_query: searchQuery });
    } catch (err) {
      if (err.name !== "AbortError") {
        setError(err.message || "Could not reach the recipe service.");
        demoStatus("Recipes", "error", err.message);
      }
    } finally {
      activeRequest.current = null;
      if (!controller.signal.aborted) setLoading(false);
    }
  }

  const safeSource = /^https?:\/\//i.test(result?.source_url || "") ? result.source_url : null;

  return (
    <section className="generated-recipe" data-demo-feature="rag">
      <form onSubmit={generate}>
        <button className="btn-primary" type="submit" disabled={loading || searchIngredients.length === 0}>
          {loading ? "Finding a recipe…" : "Find Recipes"}
        </button>
      </form>
      {loading && <p role="status">Finding recipes that match your pantry. This may take a moment.</p>}
      {error && <div role="alert"><p>{error}</p><button type="button" onClick={generate}>Retry recipes</button></div>}
      <div aria-live="polite">
        {result?.status === "ok" && result.recipe ? (
          <>
            <h2>{result.source_recipe || "Your recipe"}</h2>
            <p style={{ whiteSpace: "pre-wrap", overflowWrap: "anywhere" }}>{result.recipe}</p>
            {safeSource && <a href={safeSource} target="_blank" rel="noreferrer">View source recipe</a>}
          </>
        ) : result && <p>{result.message || "No recipe could be generated. Try adjusting your ingredients."}</p>}
      </div>
    </section>
  );
}
