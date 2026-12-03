import Image from "next/image";

type Props = { desktopSrc?: string; mobileSrc?: string };

/** Responsive editorial image; no file is rendered until provenance and use rights are cleared. */
export function AgriculturalHeroImage({ desktopSrc, mobileSrc }: Props) {
  if (!desktopSrc) return <div className="e3-hero-image e3-hero-image--pending" role="img" aria-label="Documentary agricultural photography pending rights review"><div className="e3-hero-image__pending"><strong>Documentary image pending</strong><span>Permission-cleared field research in India. Illustration, not source evidence.</span></div></div>;
  return <div className="e3-hero-image"><Image className="e3-hero-image__desktop" src={desktopSrc} alt="Agricultural field research in India; illustrative photography, not source evidence" fill priority sizes="(max-width: 900px) 100vw, 65vw" />{mobileSrc && <Image className="e3-hero-image__mobile" src={mobileSrc} alt="" aria-hidden="true" fill sizes="(max-width: 600px) 100vw, 1px" />}<span className="e3-hero-image__credit">Illustrative field photograph · not research evidence</span></div>;
}
