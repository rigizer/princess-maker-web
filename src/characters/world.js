// three.js의 getWorldPosition은 부를 때마다 조상의 행렬을 모두 다시 만든다.
// 행렬을 갱신한 직후에는 이미 계산된 값을 그대로 읽는다.
import { Matrix4 } from "three";

const matrix = new Matrix4();

export const placeOf = (node, into) =>
  into.setFromMatrixPosition(node.matrixWorld);

export const turnOf = (node, into) =>
  into.setFromRotationMatrix(matrix.extractRotation(node.matrixWorld));
