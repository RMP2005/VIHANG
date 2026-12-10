"use client";

import { useEffect, useState, type FormEvent } from "react";
import { SurveyJournal } from "../survey-journal";
import { Brand } from "../brand";

type Species = { taxon_id: number; common_name: string; scientific_name: string };
type SpeciesProfile = Species & { range: string; habitat: string; role: string; field_note: string; status: string; conservation_url: string; ecology_url: string; identification_tip?: string };
type Source = "demo" | "field";
type Prediction = { decision: "review" | "candidate"; candidates: (Species & {score: number})[]; overlay: string | null };
type Observation = Species & { request_id: string; observed_on: string | null; site: string };
type Summary = { confirmed_records: number; richness: number; shannon: number | null; simpson_1_minus_d: number | null; pielou_evenness: number | null; species_counts: (Species & { records: number })[] };

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const response = await fetch(url, options);
  const payload = await response.json().catch(() => null);
  if (!response.ok) {
    throw new Error(typeof payload?.detail === "string" ? payload.detail : "Could not complete the request. Try again.");
  }
  return payload as T;
}

const format = (value: number | null) => value === null ? "—" : value.toFixed(2);

export default function Observatory() {
  const [classes, setClasses] = useState<Species[]>([]);
  const [profiles, setProfiles] = useState<SpeciesProfile[]>([]);
  const [modelError, setModelError] = useState("");
  const [profileError, setProfileError] = useState("");
  const [file, setFile] = useState<File>();
  const [preview, setPreview] = useState("");
  const [prediction, setPrediction] = useState<Prediction>();
  const [showHeatmap, setShowHeatmap] = useState(false);
  const [selected, setSelected] = useState("");
  const [confirmed, setConfirmed] = useState(false);
  const [source, setSource] = useState<Source>("demo");
  const [observations, setObservations] = useState<Observation[]>([]);
  const [summary, setSummary] = useState<Summary>();
  const [revision, setRevision] = useState(0);
  const [requestId, setRequestId] = useState("");
  const [busy, setBusy] = useState<"predict" | "save">();
  const [error, setError] = useState("");
  const [journalError, setJournalError] = useState("");
  const [message, setMessage] = useState("");
  const [savedTaxon, setSavedTaxon] = useState<number>();
  const classIds = new Set(classes.map(item => item.taxon_id));
  const manualSpecies = profiles.filter(item => !classIds.has(item.taxon_id));
  const profileByTaxon = new Map(profiles.map(item => [item.taxon_id, item]));
  const leadingProfile = prediction?.candidates[0] && profileByTaxon.get(prediction.candidates[0].taxon_id);

  useEffect(() => {
    const controller = new AbortController();
    const options = { signal: controller.signal };
    request<{classes: Species[]}>("/api/model", options).then(data => setClasses(data.classes))
      .catch(err => { if (!controller.signal.aborted) setModelError(err.message); });
    request<SpeciesProfile[]>("/api/species", options).then(setProfiles)
      .catch(err => { if (!controller.signal.aborted) setProfileError(err.message); });
    return () => controller.abort();
  }, []);
  useEffect(() => () => { if (preview) URL.revokeObjectURL(preview); }, [preview]);

  useEffect(() => {
    const controller = new AbortController();
    setObservations([]);
    setSummary(undefined);
    setJournalError("");
    const options = { signal: controller.signal };
    Promise.all([
      request<Observation[]>(`/api/observations?source=${source}`, options),
      request<Summary>(`/api/biodiversity?source=${source}`, options),
    ]).then(([records, totals]) => {
      setObservations(records);
      setSummary(totals);
    }).catch(err => { if (!controller.signal.aborted) setJournalError(err.message); });
    return () => controller.abort();
  }, [source, revision]);

  async function identify(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!file || busy) return;
    setBusy("predict");
    setError("");
    setMessage("");
    setPrediction(undefined);
    setSelected("");
    setConfirmed(false);
    setShowHeatmap(false);
    try {
      const form = new FormData();
      form.set("file", file);
      const result = await request<Prediction>("/api/predictions", { method: "POST", body: form });
      setPrediction(result);
      setRequestId(crypto.randomUUID());
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(undefined);
    }
  }

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!selected || !confirmed || busy || !requestId) return;
    const form = new FormData(event.currentTarget);
    setBusy("save");
    setError("");
    try {
      const record = await request<Observation>("/api/observations", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ request_id: requestId, taxon_id: Number(selected), confirmed, source,
          observed_on: form.get("observed_on") || null, site: form.get("site") ?? "" }),
      });
      setMessage(`${record.common_name} saved to ${source} records.`);
      setSavedTaxon(record.taxon_id);
      setRequestId("");
      setConfirmed(false);
      setRevision(value => value + 1);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(undefined);
    }
  }

  return (
    <>
      <header className="workspace-header"><a href="/" className="brand-link" aria-label="VIHANG home"><Brand /></a><nav aria-label="Observatory"><a href="#journal">Biodiversity</a><a href="#surveys">Timed surveys</a></nav></header>
      <main className="observatory">
        <section className="intro">
          <h1>Bird observatory</h1>
          <p>Identify birds around Bengaluru, save your sightings and see where those species live and what they do in the ecosystem.</p>
        </section>
        <div id="identify" className="workbench recognition-workbench">
          <section aria-labelledby="upload-heading">
            <h2 id="upload-heading">Identify a bird</h2>
            <form onSubmit={identify}>
              <input aria-label="Choose a bird photo" id="bird-photo" className="file-input" type="file" accept="image/jpeg,image/png,image/webp"
                disabled={!!busy} onChange={event => {
                  const next = event.target.files?.[0];
                  setFile(next);
                  setPreview(next ? URL.createObjectURL(next) : "");
                  setPrediction(undefined);
                  setSelected("");
                  setConfirmed(false);
                  setRequestId("");
                  setShowHeatmap(false);
                  setMessage("");
                  setError("");
                }} />
              <label htmlFor="bird-photo" className="photo-label">
                {preview ? <img src={showHeatmap && prediction?.overlay ? prediction.overlay : preview}
                  alt={showHeatmap ? "Grad-CAM overlay of the uploaded bird" : "Uploaded bird preview"} /> :
                  <span>Choose a bird photo<small>JPEG, PNG or WebP</small></span>}
              </label>
              <div className="actions">
                <button disabled={!file || !!busy || !!modelError}>{busy === "predict" ? "Identifying…" : "Identify bird"}</button>
                {prediction?.overlay && <button className="secondary" type="button" aria-pressed={showHeatmap}
                  onClick={() => setShowHeatmap(value => !value)}>{showHeatmap ? "Show photo" : "Show heatmap"}</button>}
              </div>
            </form>
            {classes.length > 0 && <details className="metric-details">
              <summary>{classes.length} species the model can suggest</summary>
              <p>{classes.map(item => item.common_name).sort().join(", ")}.</p>
            </details>}
            {modelError && <p role="alert" className="error">{modelError} You can still record a bird you recognize.</p>}
            {error && <p role="alert" className="error">{error}</p>}
          </section>

          <section aria-labelledby="review-heading" className="review">
            <h2 id="review-heading">Review the result</h2>
            {!prediction && !requestId && !message && <p>Upload a photo to see the model’s suggestions.</p>}
            {!prediction && !requestId && !message && file && <button type="button" className="secondary" disabled={!!busy || !profiles.length} onClick={() => {
              setError("");
              setRequestId(crypto.randomUUID());
            }}>Record a bird I recognize</button>}
            {prediction && <>
              <p role="status" className="decision">{prediction.decision === "review" ? "The model couldn’t confirm a match. The bird may be outside its species list or difficult to see. Choose a species only if you recognize it." : "Model has a leading candidate. Check the photo before saving."}</p>
              <ol className="candidates">
                {prediction.candidates.map(item => <li key={item.taxon_id}>
                  <span>{item.common_name}<small>{item.scientific_name}</small></span><span>{Math.round(item.score * 100)}%</span>
                </li>)}
              </ol>
              {leadingProfile?.identification_tip && <p className="note">{leadingProfile.identification_tip}</p>}
            </>}
            {requestId && (
              <form onSubmit={save}>
                <label><span id="species-label">Species</span><select aria-labelledby="species-label" value={selected} onChange={event => { setSelected(event.target.value); setConfirmed(false); }}
                  disabled={!requestId || !!busy} required>
                  <option value="">Choose a species</option>
                  {classes.length > 0 && <optgroup label="Model species">{classes.map(item => <option key={item.taxon_id} value={item.taxon_id}>{item.common_name}</option>)}</optgroup>}
                  {manualSpecies.length > 0 && <optgroup label="Manual identification only">{manualSpecies.map(item => <option key={item.taxon_id} value={item.taxon_id}>{item.common_name}</option>)}</optgroup>}
                </select></label>
                <div className="details">
                  <label>Date <input name="observed_on" type="date" disabled={!requestId || !!busy} /></label>
                  <label>Site <input name="site" placeholder="Optional" maxLength={100} disabled={!requestId || !!busy} /></label>
                </div>
                <label className="check"><input type="checkbox" checked={confirmed} disabled={!selected || !requestId || !!busy}
                  onChange={event => setConfirmed(event.target.checked)} /> I confirmed this species in the photo.</label>
                <button disabled={!selected || !confirmed || !requestId || !!busy}>{busy === "save" ? "Saving…" : `Save ${source} sighting`}</button>
              </form>
            )}
            {message && <p className="saved-message" role="status">{message} <a href="#saved-species">See your saved species</a></p>}
          </section>
        </div>

        <section id="journal" className="journal">
          <div className="journal-heading"><h2>Biodiversity overview</h2>
            <label><span id="record-type-label">Record type</span><select aria-labelledby="record-type-label" value={source} disabled={!!busy} onChange={event => {
              setSavedTaxon(undefined);
              setMessage("");
              setSource(event.target.value as Source);
            }}>
              <option value="demo">Demo records</option><option value="field">Field records</option>
            </select></label>
          </div>
          <p>Explore the birds in your photo records, or use a <a href="#surveys">timed survey</a> to count the birds you see during a visit.</p>
          {journalError && <p role="alert" className="error">{journalError}</p>}
          {summary && <>
            <dl className="stats overview-counts">
              <div><dt>Saved sightings</dt><dd>{summary.confirmed_records}<small>Photos you reviewed and confirmed.</small></dd></div>
              <div><dt>Different species</dt><dd>{summary.richness}<small>Unique species in those sightings.</small></dd></div>
            </dl>
            {summary.confirmed_records > 0 && <details className="metric-details">
              <summary>Diversity measures for these sightings</summary>
              <dl className="stats">
                <div><dt>Shannon</dt><dd>{format(summary.shannon)}<small>Combines the number of species with how evenly they appear.</small></dd></div>
                <div><dt>Simpson</dt><dd>{format(summary.simpson_1_minus_d)}<small>How likely two sampled records represent different species.</small></dd></div>
                <div><dt>Pielou evenness</dt><dd>{format(summary.pielou_evenness)}<small>How evenly sightings are shared among species, from 0 to 1.</small></dd></div>
              </dl>
            </details>}
          </>}
          <section id="saved-species" className="saved-species" aria-labelledby="saved-species-title">
            <h3 id="saved-species-title">Species you’ve recorded</h3>
            {profileError && <p role="alert" className="error">Could not load the species reference library.</p>}
            {summary && (summary.species_counts.length ? <>
              <p>Habitat and ecological role come from species references. Sighting totals come from your records.</p>
              {summary.species_counts.map((item, index) => {
                const profile = profileByTaxon.get(item.taxon_id);
                return (
                  <details key={item.taxon_id} className="recorded-species" open={savedTaxon ? savedTaxon === item.taxon_id : index === 0}>
                    <summary><span>{item.common_name}<small><i>{item.scientific_name}</i></small></span>
                      <span>{item.records} {item.records === 1 ? "sighting" : "sightings"}</span></summary>
                    {profile ? <>
                      <dl className="species-facts">
                        <div><dt>Where it’s found</dt><dd>{profile.range} {profile.habitat}</dd></div>
                        <div><dt>Ecological role</dt><dd>{profile.role}</dd></div>
                        <div><dt>What to note in a survey</dt><dd>{profile.field_note}</dd></div>
                        <div><dt>Global conservation status</dt><dd>{profile.status} · IUCN Red List</dd></div>
                      </dl>
                      <p className="species-sources"><a href={profile.ecology_url}>Ecology source</a> <a href={profile.conservation_url}>Range and conservation</a></p>
                    </> : <p className="species-sources">A reference profile is unavailable for this species.</p>}
                  </details>
                );
              })}
              <p className="note species-region"><a href="https://www.bengalurusustainabilityforum.org/wp-content/uploads/2024/09/City-Biodiversity-Index-Bangalore_26-August-2024.pdf">Bengaluru biodiversity reference</a></p>
            </> : <p>No {source} sightings saved yet. Confirm a bird above to see its profile here.</p>)}
          </section>
          {observations.length > 0 && <details className="metric-details">
            <summary>Recent sightings</summary>
            <ul className="sightings">{observations.map(item => <li key={item.request_id}>
              <span>{item.common_name}<small>{item.scientific_name}</small></span>
              <span>{[item.observed_on, item.site].filter(Boolean).join(" · ")}</span>
            </li>)}</ul>
          </details>}
        </section>
        <SurveyJournal key={source} source={source} />
      </main>
    </>
  );
}
