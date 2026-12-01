import { API, authHeaders } from '../lib/api';
import { useEffect, useRef, useState } from "react";

const DEMO_INGREDIENTS = [
  "bananas",
  "blueberries",
  "flour",
  "sugar",
  "eggs",
  "milk",
  "butter",
  "baking powder",
];
const DEMO_QUERY = "blueberry muffin";


export default function GenerateRecipe({ ingredients, onOptions, user }) {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const activeRequest = useRef(null);
  const demoUsernames = new Set(["seannosh", "seannoshdemo@gmail.com"]);
  const isDemoAccount = demoUsernames.has(user?.trim().toLowerCase());

  useEffect(() => () => activeRequest.current?.abort(), []);

  async function generate(event) {
    event.preventDefault();
    if (activeRequest.current || ingredients.length === 0) return;
    const controller = new AbortController();
    activeRequest.current = controller;
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const searchIngredients = isDemoAccount ? DEMO_INGREDIENTS : ingredients;
      const searchQuery = isDemoAccount ? DEMO_QUERY : "";
      const response = await fetch(`${API}/recipes/options`, {
        method: "POST",
        headers: { "Content-Type": "application/json", ...authHeaders() },
        body: JSON.stringify({
          ingredients: searchIngredients,
          user_query: searchQuery,
        }),
        signal: controller.signal,
      });
      const data = await response.json().catch(() => null);
      if (!response.ok) {
        const detail = data?.detail;
        throw new Error(typeof detail === "string" ? detail : "Could not generate a recipe. Please try again.");
      }
      if (!data?.status) throw new Error("The server returned an unexpected recipe response.");
      onOptions(data, {
        ingredients: [...searchIngredients],
        user_query: searchQuery,
      });
    } catch (err) {
      if (err.name !== "AbortError") setError(err.message || "Could not reach the recipe service.");
    } finally {
      activeRequest.current = null;
      if (!controller.signal.aborted) setLoading(false);
    }
  }

  const safeSource = /^https?:\/\//i.test(result?.source_url || "") ? result.source_url : null;

  return (
    <section className="generated-recipe">
      <form onSubmit={generate}>
        <button className="btn-primary" type="submit" disabled={loading}>
          {loading ? "Finding a recipe…" : "Find Recipes"}
        </button>
      </form>
      {loading && <p role="status">Finding recipes that match your pantry. This may take a moment.</p>}
      {error && <p role="alert">{error}</p>}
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
