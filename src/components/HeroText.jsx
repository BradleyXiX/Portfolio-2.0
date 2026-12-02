import { FlipWords } from "./FlipWords";

const HERO_WORDS = ["Secure", "Modern", "Scalable"];

const HeroText = () => {
  return (
    <div className="z-10 mt-20 w-full min-w-0 text-center md:mt-40 md:text-left rounded-3xl bg-clip-text">
      <div className="flex flex-col c-space">
        <h1 className="text-4xl font-medium">Hi, I'm Bradley</h1>

        {/* Desktop Copy */}
        <div className="hidden md:flex flex-col items-start">
          <p className="text-5xl font-medium text-neutral-300">
            A Developer <br /> Dedicated to Crafting
          </p>
          <div className="relative min-h-[1.15em] max-w-full overflow-hidden">
            <FlipWords
              words={HERO_WORDS}
              className="font-black text-white text-8xl"
            />
          </div>
          <p className="text-4xl font-medium text-neutral-300">
            Web Solutions
          </p>
        </div>

        {/* Mobile Copy */}
        <div className="mt-6 flex flex-col space-y-2 md:hidden">
          <p className="text-5xl font-black text-neutral-300">I Build</p>
          <div className="relative min-h-[1.15em] max-w-full overflow-hidden">
            <FlipWords
              words={HERO_WORDS}
              className="hero-word-mobile font-bold text-white"
            />
          </div>
          <p className="text-4xl font-black text-neutral-300">
            Software Applications
          </p>
        </div>
      </div>
    </div>
  );
};

export default HeroText;
