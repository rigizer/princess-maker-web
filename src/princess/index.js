import { loadPrincess } from "./load";
import { createRig } from "./rig";

export async function openPrincess() {
  return createRig(await loadPrincess());
}
