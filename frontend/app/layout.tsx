import type { Metadata } from "next";
import "./styles.css";

export const metadata: Metadata = {
  title: "VIHANG Observatory",
  description: "Identify and record local bird sightings.",
};

export default function Layout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}
