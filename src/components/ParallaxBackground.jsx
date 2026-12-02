const ParallaxBackground = ({ shouldLoadMedia = true }) => {
  if (!shouldLoadMedia) {
    return (
      <section
        className="absolute inset-0 z-0 bg-black/40 pointer-events-none"
        aria-hidden="true"
      />
    );
  }

  return (
    <section
      className="absolute inset-0 z-0 pointer-events-none select-none overflow-hidden"
      style={{ width: "100vw", left: "calc(50% - 50vw)" }}
      aria-hidden="true"
    >
      {/* Responsive composited hero backdrop (sky + mountains + planets); original layer sources preserved in public/assets/ */}
      <picture className="block absolute inset-0 w-full h-full">
        <source
          media="(max-width: 853px)"
          srcSet="/assets/optimized/hero-backdrop-mobile.webp"
          type="image/webp"
        />
        <source
          srcSet="/assets/optimized/hero-backdrop-desktop.webp"
          type="image/webp"
        />
        <img
          src="/assets/sky.jpg"
          alt=""
          aria-hidden="true"
          width={1440}
          height={807}
          loading="eager"
          decoding="async"
          fetchPriority="high"
          className="w-full h-screen object-cover object-bottom"
        />
      </picture>
      <div className="absolute inset-0 bg-black/40" />
    </section>
  );
};

export default ParallaxBackground;
