"use client";

import { useEffect, useState, type FormEvent } from "react";
import { SurveyJournal } from "../survey-journal";
import { Brand } from "../brand";

type Species = { taxon_id: number; common_name: string; scientific_name: string };
type Source = "demo" | "field";
type Prediction = { decision: "review" | "candidate"; candidates: (Species & {score: number})[]; overlay: string | null };
type Observation = Species & { request_id: string; observed_on: string | null; site: string };
type Summary = { confirmed_records: number; richness: number; shannon: number | null; simpson_1_minus_d: number | null; pielou_evenness: number | null };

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
  const [species, setSpecies] = useState<Species[]>([]);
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

  useEffect(() => {
    request<{classes: Species[]}>("/api/model").then(data => setSpecies(data.classes))
      .catch(err => setError(err.message));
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
      <header className="workspace-header"><a href="/" className="brand-link" aria-label="VIHANG home"><Brand /></a><nav aria-label="Observatory"><a href="#journal">Sightings</a><a href="#surveys">Biodiversity</a></nav></header>
      <main className="observatory">
        <section className="intro">
          <h1>Bird observatory</h1>
          <p>Identify and record bird sightings around Bengaluru. The live demo suggests matches for six species and was trained on photos from across India.</p>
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
                <button disabled={!file || !!busy}>{busy === "predict" ? "Identifying…" : "Identify bird"}</button>
                {prediction?.overlay && <button className="secondary" type="button" aria-pressed={showHeatmap}
                  onClick={() => setShowHeatmap(value => !value)}>{showHeatmap ? "Show photo" : "Show heatmap"}</button>}
              </div>
            </form>
            {error && <p role="alert" className="error">{error}</p>}
          </section>

          <section aria-labelledby="review-heading" className="review">
            <h2 id="review-heading">Review the result</h2>
            {!prediction && <p>Upload a photo to see the model’s suggestions.</p>}
            {prediction && <>
              <p role="status" className="decision">{prediction.decision === "review" ? "Model is unsure. Review the suggestions manually." : "Model has a leading candidate. Check the photo before saving."}</p>
              <ol className="candidates">
                {prediction.candidates.map(item => <li key={item.taxon_id}>
                  <span>{item.common_name}<small>{item.scientific_name}</small></span><span>{Math.round(item.score * 100)}%</span>
                </li>)}
              </ol>
              <form onSubmit={save}>
                <label><span id="species-label">Species</span><select aria-labelledby="species-label" value={selected} onChange={event => { setSelected(event.target.value); setConfirmed(false); }}
                  disabled={!requestId || !!busy} required>
                  <option value="">Choose a species</option>
                  {species.map(item => <option key={item.taxon_id} value={item.taxon_id}>{item.common_name}</option>)}
                </select></label>
                <div className="details">
                  <label>Date <input name="observed_on" type="date" disabled={!requestId || !!busy} /></label>
                  <label>Site <input name="site" placeholder="Optional" maxLength={100} disabled={!requestId || !!busy} /></label>
                </div>
                <label className="check"><input type="checkbox" checked={confirmed} disabled={!selected || !requestId || !!busy}
                  onChange={event => setConfirmed(event.target.checked)} /> I confirmed this species in the photo.</label>
                <button disabled={!selected || !confirmed || !requestId || !!busy}>{busy === "save" ? "Saving…" : `Save ${source} sighting`}</button>
                <p role="status">{message}</p>
              </form>
            </>}
          </section>
        </div>

        <section id="journal" className="journal">
          <div className="journal-heading"><h2>Biodiversity overview</h2>
            <label><span id="record-type-label">Record type</span><select aria-labelledby="record-type-label" value={source} disabled={!!busy} onChange={event => setSource(event.target.value as Source)}>
              <option value="demo">Demo records</option><option value="field">Field records</option>
            </select></label>
          </div>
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
          <h3 className="sighting-title">Sighting journal</h3>
          {summary && (observations.length === 0 ? <p>No {source} sightings saved yet.</p> :
            <ul className="sightings">{observations.map(item => <li key={item.request_id}>
              <span>{item.common_name}<small>{item.scientific_name}</small></span>
              <span>{[item.observed_on, item.site].filter(Boolean).join(" · ")}</span>
            </li>)}</ul>)}
        </section>
        <SurveyJournal key={source} source={source} />
      </main>
    </>
  );
}
