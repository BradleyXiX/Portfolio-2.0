import { Suspense, useCallback, useEffect, useRef } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import { Float } from "@react-three/drei";
import { easing } from "maath";
import { Astronaut } from "./Astronaut";

function Rig({ active = true }) {
  return useFrame((state, delta) => {
    if (!active) return;
    easing.damp3(
      state.camera.position,
      [state.mouse.x / 10, 1 + state.mouse.y / 10, 3],
      0.5,
      delta
    );
  });
}

const HeroScene = ({ isMobile, isVisible = true, shouldAnimate = true }) => {
  const canvasElRef = useRef(null);
  const handlersRef = useRef(null);

  useEffect(() => {
    return () => {
      if (canvasElRef.current && handlersRef.current) {
        canvasElRef.current.removeEventListener(
          "webglcontextlost",
          handlersRef.current.onLost
        );
        canvasElRef.current.removeEventListener(
          "webglcontextrestored",
          handlersRef.current.onRestored
        );
      }
      canvasElRef.current = null;
      handlersRef.current = null;
    };
  }, []);

  const handleCreated = useCallback(({ gl, invalidate }) => {
    const domElement = gl?.domElement;
    if (!domElement) return;
    if (canvasElRef.current && handlersRef.current) {
      canvasElRef.current.removeEventListener(
        "webglcontextlost",
        handlersRef.current.onLost
      );
      canvasElRef.current.removeEventListener(
        "webglcontextrestored",
        handlersRef.current.onRestored
      );
    }
    const onLost = (event) => {
      event.preventDefault();
    };
    const onRestored = () => {
      invalidate();
    };
    canvasElRef.current = domElement;
    handlersRef.current = { onLost, onRestored };
    domElement.addEventListener("webglcontextlost", onLost, false);
    domElement.addEventListener("webglcontextrestored", onRestored, false);
  }, []);

  return (
    <Canvas
      camera={{ position: [0, 1, 3] }}
      dpr={[1, 1.75]}
      frameloop={isVisible ? "always" : "never"}
      onCreated={handleCreated}
    >
      <Suspense fallback={null}>
        <Float
          speed={shouldAnimate ? 1 : 0}
          floatIntensity={shouldAnimate ? 1 : 0}
          rotationIntensity={shouldAnimate ? 1 : 0}
        >
          <Astronaut
            scale={isMobile ? 0.23 : undefined}
            position={isMobile ? [0, -1.5, 0] : undefined}
            paused={!shouldAnimate}
          />
        </Float>
        <Rig active={shouldAnimate} />
      </Suspense>
    </Canvas>
  );
};

export default HeroScene;
