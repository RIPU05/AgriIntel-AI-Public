import { getImageProps } from "next/image";

type Props = { desktopSrc: string; mobileSrc: string };

/** One responsive request per viewport, with distinct supplied desktop/mobile crops. */
export function AgriculturalHeroImage({ desktopSrc, mobileSrc }: Props) {
  const { props: desktopProps } = getImageProps({
    src: desktopSrc, alt: "", width: 1672, height: 941,
    sizes: "(min-width: 601px) 65vw, 100vw", quality: 75,
  });
  const { props: { srcSet: mobileSet } } = getImageProps({
    src: mobileSrc,
    alt: "AI-generated illustrative scene of two people examining plants during agricultural field research; not research evidence",
    width: 900, height: 1200, sizes: "100vw", quality: 75,
  });

  return <div className="e3-hero-image">
    <picture>
      <source media="(max-width: 600px)" srcSet={mobileSet} sizes="100vw" />
      {/* getImageProps permits art direction without fetching both crops. */}
      <img {...desktopProps} alt="AI-generated illustrative agricultural field research; not research evidence" className="e3-hero-image__photo" loading="eager" fetchPriority="high" />
    </picture>
    <span className="e3-hero-image__credit">AI-generated illustrative imagery</span>
  </div>;
}
