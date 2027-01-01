import { loadCharacter } from "./load";
import { createRig } from "./rig";
import { keepColours } from "./soft";

export { prefetch } from "./load";
export async function openCharacter(style) {
  const model = await loadCharacter(style.name),
    visible = keepColours();
  try {
    return createRig(model, style);
  } finally {
    visible();
  }
}
