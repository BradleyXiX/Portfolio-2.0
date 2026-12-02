import { Component, Suspense, useCallback, useEffect, useRef } from "react";
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { Float, useGLTF } from "@react-three/drei";
import { easing } from "maath";
import { Astronaut } from "./Astronaut";

const HERO_MODEL_URL = "/models/tenhun_falling_spaceman_fanart.glb";

class SceneCanvasErrorBoundary extends Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError() {
    return { hasError: true };
  }

  componentDidCatch() {
    useGLTF.clear(HERO_MODEL_URL);
    if (typeof this.props.onError === "function") {
      this.props.onError("glb-load-error");
    }
  }

  render() {
    if (this.state.hasError) {
      return null;
    }
    return this.props.children;
  }
}

export default function HeroScene({
  isMobile,
  isVisible,
  prefersReducedMotion,
  shouldAnimate,
  isSceneReady = false,
  onSceneReady,
  onSceneError,
}) {
  const canvasElRef = useRef(null);
  const contextLostHandlerRef = useRef(null);

  useEffect(() => {
    return () => {
      if (canvasElRef.current && contextLostHandlerRef.current) {
        canvasElRef.current.removeEventListener(
          "webglcontextlost",
          contextLostHandlerRef.current
        );
      }
      canvasElRef.current = null;
      contextLostHandlerRef.current = null;
    };
  }, []);

  const handleCreated = useCallback(
    ({ gl, invalidate }) => {
      const domElement = gl?.domElement;
      if (!domElement) return;
      if (canvasElRef.current && contextLostHandlerRef.current) {
        canvasElRef.current.removeEventListener(
          "webglcontextlost",
          contextLostHandlerRef.current
        );
      }
      const handleContextLost = (event) => {
        event.preventDefault();
        if (typeof onSceneError === "function") {
          onSceneError("webgl-context-lost");
        }
      };
      canvasElRef.current = domElement;
      contextLostHandlerRef.current = handleContextLost;
      domElement.addEventListener("webglcontextlost", handleContextLost, false);
      invalidate();
    },
    [onSceneError]
  );

  return (
    <Canvas
      camera={{ position: [0, 1, 3] }}
      gl={{ alpha: true, antialias: true }}
      onCreated={handleCreated}
      frameloop={
        !isVisible ? "never" : shouldAnimate && isSceneReady ? "always" : "demand"
      }
    >
      <SceneLifecycleController
        isVisible={isVisible}
        shouldAnimate={shouldAnimate}
        prefersReducedMotion={prefersReducedMotion}
      />
      <SceneCanvasErrorBoundary onError={onSceneError}>
        <Suspense fallback={null}>
          <Float enabled={shouldAnimate}>
            <Astronaut
              scale={isMobile && 0.23}
              position={isMobile && [0, -1, 0]}
              paused={!shouldAnimate}
              reducedMotion={prefersReducedMotion}
              onModelVisibleFrame={onSceneReady}
            />
          </Float>
        </Suspense>
      </SceneCanvasErrorBoundary>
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

    if (frameloop === "always") {
      if (prev !== "always") clock.elapsedTime = savedElapsedRef.current;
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
