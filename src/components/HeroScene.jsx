import { Suspense, useEffect, useRef } from "react";
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { Float } from "@react-three/drei";
import { easing } from "maath";
import { Astronaut } from "./Astronaut";
import Loader from "./Loader";

export default function HeroScene({
  isMobile,
  isVisible,
  prefersReducedMotion,
  shouldAnimate,
}) {
  return (
    <Canvas
      camera={{ position: [0, 1, 3] }}
      frameloop={
        shouldAnimate
          ? "always"
          : isVisible && prefersReducedMotion
            ? "demand"
            : "never"
      }
    >
      <SceneLifecycleController
        isVisible={isVisible}
        shouldAnimate={shouldAnimate}
        prefersReducedMotion={prefersReducedMotion}
      />
      <Suspense fallback={<Loader />}>
        <Float enabled={shouldAnimate}>
          <Astronaut
            scale={isMobile && 0.23}
            position={isMobile && [0, -1.5, 0]}
            paused={!shouldAnimate}
            reducedMotion={prefersReducedMotion}
          />
        </Float>
      </Suspense>
      <Rig active={shouldAnimate} reducedMotion={prefersReducedMotion} />
    </Canvas>
  );
}

/**
 * Preserves THREE.Clock elapsedTime across R3F frameloop transitions
 * (R3F's setFrameloop resets clock.elapsedTime to 0 on toggle) and
 * triggers a single settled frame when entering reduced-motion while visible.
 */
function SceneLifecycleController({
  isVisible,
  shouldAnimate,
  prefersReducedMotion,
}) {
  const { clock, invalidate, frameloop } = useThree();
  const savedElapsedRef = useRef(0);
  const prevFrameloopRef = useRef(frameloop);

  useFrame((state) => {
    if (shouldAnimate) {
      savedElapsedRef.current = state.clock.elapsedTime;
    }
  });

  useEffect(() => {
    const prev = prevFrameloopRef.current;
    prevFrameloopRef.current = frameloop;

    if (frameloop === "always" && prev !== "always") {
      clock.elapsedTime = savedElapsedRef.current;
      invalidate();
    } else if (frameloop === "demand" && isVisible && prefersReducedMotion) {
      invalidate();
    }
  }, [clock, frameloop, invalidate, isVisible, prefersReducedMotion]);

  return null;
}

function Rig({ active, reducedMotion }) {
  const { camera, invalidate } = useThree();

  useEffect(() => {
    if (reducedMotion) {
      camera.position.set(0, 1, 3);
      invalidate();
    }
  }, [camera, invalidate, reducedMotion]);

  return useFrame((state, delta) => {
    if (!active) return;
    const safeDelta = Math.min(delta, 0.05);
    easing.damp3(
      state.camera.position,
      [state.mouse.x / 10, 1 + state.mouse.y / 10, 3],
      0.5,
      safeDelta
    );
  });
}
