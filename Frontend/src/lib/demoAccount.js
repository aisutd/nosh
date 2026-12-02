const DEMO_IDENTITIES = new Set(["seannosh", "seannoshdemo@gmail.com"]);

export const DEMO_INGREDIENTS = [
  "bananas",
  "blueberries",
  "flour",
  "sugar",
  "eggs",
  "milk",
  "butter",
  "baking powder",
  "blueberry pie filling",
];

export const DEMO_QUERY = "blueberry muffin";

export function isDemoAccount(account) {
  return [account?.username, account?.email].some(
    (identity) => DEMO_IDENTITIES.has(identity?.trim().toLowerCase())
  );
}
