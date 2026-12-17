// Small wrapper around localStorage. A setting you choose, like a calculator value, is saved in this browser only.
const PREFIX = "rtu:";

export function load(key, fallback) {
  try {
    const value = localStorage.getItem(PREFIX + key);
    return value === null ? fallback : JSON.parse(value);
  } catch (error) {
    return fallback;
  }
}

export function save(key, value) {
  try {
    localStorage.setItem(PREFIX + key, JSON.stringify(value));
  } catch (error) {
    /* Storage is off, for example in a private window. The setting then lasts until you leave the page. */
  }
}
