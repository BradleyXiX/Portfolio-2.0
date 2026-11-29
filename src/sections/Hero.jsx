import { Component, Suspense, useEffect, useRef } from "react";
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import HeroText from "../components/HeroText";
import ParallaxBackground from "../components/ParallaxBackground";
import { Astronaut } from "../components/Astronaut";
import { useMediaQuery } from "react-responsive";
import { easing } from "maath";
import { Float } from "@react-three/drei";
import Loader from "../components/Loader";
import { useSectionActivity } from "../utils/useSectionActivity";

class HeroCanvasErrorBoundary extends Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError() {
    return { hasError: true };
  }

  render() {
    if (this.state.hasError) {
      return null;
    }
    return this.props.children;
  }
}

const Hero = () => {
  const heroRef = useRef(null);
  const isMobile = useMediaQuery({ maxWidth: 853 });
  const { isVisible, prefersReducedMotion, shouldAnimate } = useSectionActivity(
    heroRef,
    { rootMargin: "150px 0px" }
  );

  return (
    <section
      id="Home"
      ref={heroRef}
      className="flex items-start justify-center md:items-start md:justify-start min-h-screen overflow-hidden c-space"
    >
      <HeroText />
      <ParallaxBackground />
      <figure
        className="absolute inset-0"
        style={{ width: "100vw", height: "100vh" }}
      >
        <HeroCanvasErrorBoundary>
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
        </HeroCanvasErrorBoundary>
      </figure>
    </section>
  );
};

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
      // Runs after R3F's setFrameloop("always") updates store and resets elapsedTime to 0
      clock.elapsedTime = savedElapsedRef.current;
      invalidate();
    } else if (frameloop === "demand" && isVisible && prefersReducedMotion) {
      // Render one settled frame in demand mode without starting a loop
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
    // Cap delta so any resume or frame hiccup never causes a sudden camera jump
    const safeDelta = Math.min(delta, 0.05);
    easing.damp3(
      state.camera.position,
      [state.mouse.x / 10, 1 + state.mouse.y / 10, 3],
      0.5,
      safeDelta
    );
  });
}

export default Hero;
