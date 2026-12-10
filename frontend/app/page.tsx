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
        <section className="landing-hero" aria-labelledby="landing-title">
          <h1 id="landing-title">Intelligence<br />for the wild.</h1>
          <p>Identify birds from a photo and record sightings around Bengaluru.</p>
          <Link href="/observatory" className="explore-model">Explore the model <span aria-hidden="true">↗</span></Link>
          <a className="story-jump" href="#identify">See how it works <span aria-hidden="true">↓</span></a>
        </section>
        <section className="story-slide story-slide--left" id="identify" aria-labelledby="identify-title">
          <div className="story-stack">
            <div className="story-card">
              <h2 id="identify-title">From photo to species</h2>
              <p>Upload a bird photo. The six-species model suggests up to three matches. A heatmap shows which parts of the photo influenced its first choice.</p>
              <Link href="/observatory">Try a bird photo</Link>
            </div>
            <p className="story-note">You choose the species to save. If the photo is unclear, leave it unconfirmed.</p>
          </div>
        </section>
        <section className="story-slide story-slide--right" aria-labelledby="record-title">
          <div className="story-stack">
            <div className="story-card">
              <h2 id="record-title">From sightings to surveys</h2>
              <p>Keep a journal of confirmed sightings. Add a timed survey to record how many birds you saw, where you looked and what the habitat was like.</p>
              <Link href="/observatory#surveys">Explore biodiversity reports</Link>
            </div>
            <p className="story-note">Repeat surveys with similar effort to compare what you observe across visits.</p>
          </div>
        </section>
      </main>
      <footer className="landing-footer">
        <p className="flight-hint">Move your cursor through the sky to guide a bird.</p>
        <Link className="habitat-link" href="/habitat">Explore the woodland habitat</Link>
      </footer>
    </div>
  );
}
