import Link from "next/link";
import { Brand } from "./brand";
import { FlightBackdrop } from "./flight-backdrop";
import "./landing.css";

export default function Home() {
  return (
    <div className="landing">
      <FlightBackdrop />
      <div className="landing-intro" aria-hidden="true"><Brand /></div>
      <header className="landing-header">
        <Link href="/" className="brand-link" aria-label="VIHANG home"><Brand /></Link>
        <nav aria-label="Main navigation">
          <Link href="/observatory">Observatory</Link>
          <Link href="/observatory#surveys">Biodiversity</Link>
        </nav>
      </header>
      <main className="landing-main">
        <h1>Intelligence<br />for the wild.</h1>
        <p>Identify South Indian birds from a photo and record the biodiversity you observe.</p>
        <Link href="/observatory" className="explore-model">Explore the model <span aria-hidden="true">↗</span></Link>
      </main>
      <footer className="landing-footer">
        <span>Asian Green Bee-eater <i lang="la">Merops orientalis</i></span>
        <Link href="/habitat">Explore the woodland habitat</Link>
      </footer>
    </div>
  );
}
