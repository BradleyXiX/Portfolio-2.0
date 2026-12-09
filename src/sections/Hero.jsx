import { lazy, Suspense } from "react";
import { useMediaQuery } from "react-responsive";
import HeroText from "../components/HeroText";
import ParallaxBackground from "../components/ParallaxBackground";
import CanvasErrorBoundary from "../components/CanvasErrorBoundary";

const HeroScene = lazy(() => import("../components/HeroScene"));

const Hero = () => {
  const isMobile = useMediaQuery({ maxWidth: 853 });
  return (
    <section id="Home" className="flex items-start justify-center md:items-start md:justify-start min-h-screen overflow-hidden c-space">
      <HeroText />
      <ParallaxBackground />
      <figure
        className="absolute inset-0"
        style={{ width: "100vw", height: "100vh" }}
      >
        <CanvasErrorBoundary>
          <Suspense fallback={null}>
            <HeroScene isMobile={isMobile} />
          </Suspense>
        </CanvasErrorBoundary>
      </figure>
    </section>
  );
};

export default Hero;
