import type { Metadata } from "next";
import Link from "next/link";
import { Brand } from "../brand";
import { HabitatPreview } from "./preview";
import "./habitat.css";

export const metadata: Metadata = {
  title: "The woodland edge | VIHANG",
  description: "Explore a Western Ghats-inspired woodland and enter the bird observatory.",
};

export default function HabitatPage() {
  return (
    <>
      <header>
        <Link href="/" className="brand-link" aria-label="VIHANG home"><Brand /></Link>
        <nav aria-label="VIHANG">
          <Link href="/observatory">Observatory</Link>
          <Link href="/observatory#surveys">Surveys</Link>
        </nav>
      </header>
      <main className="habitat-page">
        <div className="habitat-intro">
          <h1>The woodland edge</h1>
          <div>
            <p>Follow a stream through a Western Ghats-inspired forest. See how water, canopy and a clearing shape the places birds use.</p>
            <Link className="habitat-entry" href="/observatory">Identify a bird</Link>
          </div>
        </div>
        <HabitatPreview />
      </main>
    </>
  );
}
