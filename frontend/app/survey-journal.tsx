"use client";

import { useEffect, useState, type FormEvent } from "react";

type Source = "field" | "demo";
type CountRow = { id: string; species: string; count: string };
type Survey = {
  request_id: string;
  source: Source;
  site: string;
  observed_on: string;
  start_time: string;
  duration_minutes: number;
  counts: Record<string, number>;
  habitat_notes?: string;
  follow_up?: string;
};
type SurveyReport = {
  survey: Survey;
  summary: {
    confirmed_records: number;
    richness: number;
    shannon: number | null;
    simpson_1_minus_d: number | null;
    pielou_evenness: number | null;
    chao1: number | null;
  };
};

const metrics = [
  ["confirmed_records", "Individuals", "All birds counted during the visit."],
  ["richness", "Species richness", "How many different species were seen."],
  ["shannon", "Shannon", "Combines the number of species with how evenly birds are spread across them."],
  ["simpson_1_minus_d", "Simpson (1 − D)", "How likely two sampled birds represent different species."],
  ["pielou_evenness", "Pielou evenness", "How evenly birds are spread across observed species, from 0 to 1."],
  ["chao1", "Chao1", "Estimates total richness using species seen only once or twice."],
] as const;

function measured(value: number | null) {
  return value === null ? "—" : Number.isInteger(value) ? String(value) : value.toFixed(3);
}

const impactEvidence = "This checklist documents which birds were recorded during one visit. Compare repeat visits with similar effort and conditions to assess change. Habitat recovery and climate effects require separate evidence.";
const targets = [
  { id: "15.5", link: "https://sdgs.un.org/goals/goal15#targets_and_indicators", purpose: "Use repeat checklists to monitor local biodiversity and guide habitat follow-up." },
  { id: "13.3", link: "https://sdgs.un.org/goals/goal13#targets_and_indicators", purpose: "Use survey records to teach how season and weather can affect which birds are seen." },
];

function impactContext(survey: SurveyReport) {
  if (survey.survey.source === "demo") return "Demo checklist for practice. Use reviewed field surveys for site evidence.";
  const { richness, confirmed_records } = survey.summary;
  if (!confirmed_records) return "The observer confirmed zero birds during this visit. Repeat the visit before interpreting local absence.";
  return `The observer counted ${confirmed_records} ${confirmed_records === 1 ? "bird" : "birds"} across ${richness} species in ${survey.survey.duration_minutes} minutes.`;
}

function exportReport(report: SurveyReport) {
  const { survey, summary } = report;
  const documentText = [
    "VIHANG · Standardized bird survey",
    `Record type: ${survey.source}`,
    `Site: ${survey.site}`,
    `Date: ${survey.observed_on}`,
    `Local start time: ${survey.start_time}`,
    `Duration: ${survey.duration_minutes} minutes`,
    "",
    "Reviewed counts of individual birds",
    ...Object.entries(survey.counts).map(([species, count]) => `${species}: ${count}`),
    "",
    ...metrics.map(([metric, label]) => `${label}: ${measured(summary[metric])}`),
    "",
    "This report describes a single survey. Chao1 estimates richness from singletons and doubletons. A dash marks a metric that is undefined for these counts.",
    "",
    "Environmental impact and follow-up",
    impactContext(report), impactEvidence,
    `Habitat observations: ${survey.habitat_notes || "None recorded"}`,
    `Suggested follow-up: ${survey.follow_up || "None recorded"}`,
    ...targets.map(target => `SDG ${target.id} — ${target.purpose} ${target.link}`),
  ].join("\n");
  const url = URL.createObjectURL(new Blob([documentText], { type: "text/plain;charset=utf-8" }));
  const link = document.createElement("a");
  link.href = url;
  link.download = `vihang-${survey.source}-survey-${survey.observed_on}.txt`;
  link.click();
  window.setTimeout(() => URL.revokeObjectURL(url), 1_000);
}

export function SurveyJournal({ source }: { source: Source }) {
  const [rows, setRows] = useState<CountRow[]>([]);
  const [history, setHistory] = useState<Survey[]>([]);
  const [report, setReport] = useState<SurveyReport>();
  const [requestId, setRequestId] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    const controller = new AbortController();
    fetch(`/api/surveys?source=${source}`, { signal: controller.signal })
      .then(response => {
        if (!response.ok) throw new Error("Could not load saved surveys.");
        return response.json() as Promise<Survey[]>;
      })
      .then(setHistory)
      .catch(err => { if (!controller.signal.aborted) setError(err.message); });
    return () => controller.abort();
  }, [source]);

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const values = new FormData(form);
    const names = rows.map(row => row.species.trim().toLowerCase());
    if (names.includes("") || new Set(names).size !== rows.length) {
      setError("Enter one count for each species and remove duplicate species.");
      return;
    }
    const key = requestId || crypto.randomUUID();
    setRequestId(key);
    setBusy(true);
    setError("");
    try {
      const response = await fetch("/api/surveys", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          request_id: key, source, site: values.get("site"), observed_on: values.get("observed_on"),
          start_time: values.get("start_time"), duration_minutes: Number(values.get("duration_minutes")),
          standardized_complete: values.has("standardized_complete"),
          habitat_notes: values.get("habitat_notes"), follow_up: values.get("follow_up"),
          counts: Object.fromEntries(rows.map(row => [row.species.trim(), Number(row.count)])),
        }),
      });
      const result = await response.json();
      if (!response.ok) throw new Error(typeof result.detail === "string" ? result.detail : "Check the site and count details.");
      setReport(result);
      setHistory(items => [result.survey, ...items.filter(item => item.request_id !== key)]);
      setRequestId("");
      setRows([]);
      form.reset();
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  async function open(id: string) {
    setBusy(true);
    setError("");
    try {
      const response = await fetch(`/api/surveys/${id}`);
      if (!response.ok) throw new Error("Could not load this survey.");
      setReport(await response.json());
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <section id="surveys" className="journal" aria-labelledby="survey-heading">
      <h2 id="survey-heading">Timed bird surveys</h2>
      <p>Spend 20 minutes at a lake, for example, and count each bird you can confirm once. If you see two mynas and one kingfisher, enter those counts. Repeat at the same site with similar effort to compare visits.</p>
      <div className="workbench survey">
        <section aria-labelledby="survey-entry-heading">
          <h3 id="survey-entry-heading">New {source} survey</h3>
          <form onSubmit={save}>
            <fieldset disabled={busy}>
              <div className="details">
                <label>Survey site<input name="site" required maxLength={100} /></label>
                <label>Survey date<input name="observed_on" type="date" required /></label>
                <label>Local start time<input name="start_time" type="time" required /></label>
                <label>Duration in minutes<input name="duration_minutes" type="number" min={1} max={1440} required /></label>
              </div>
              {rows.map((row, index) => <div className="survey-row" key={row.id}>
                <label>{`Species ${index + 1}`}<input value={row.species} required maxLength={100}
                  onChange={event => setRows(items => items.map(item => item.id === row.id ? { ...item, species: event.target.value } : item))} /></label>
                <label>{`Count ${index + 1}`}<input value={row.count} type="number" min={1} max={1000000} required
                  onChange={event => setRows(items => items.map(item => item.id === row.id ? { ...item, count: event.target.value } : item))} /></label>
                <button className="secondary" type="button" aria-label={`Remove species ${index + 1}`}
                  onClick={() => setRows(items => items.filter(item => item.id !== row.id))}>Remove</button>
              </div>)}
              <button className="secondary" type="button" disabled={rows.length >= 200}
                onClick={() => setRows(items => [...items, { id: crypto.randomUUID(), species: "", count: "" }])}>Add species</button>
              {rows.length === 0 && <p className="note">Leave the list empty for a complete survey with zero confirmed birds.</p>}
              <details className="metric-details survey-notes">
                <summary>Add habitat notes</summary>
                <label>Habitat observations <small>Optional. Describe what you saw, such as litter near the bank.</small>
                  <textarea name="habitat_notes" rows={2} maxLength={500} /></label>
                <label>Suggested follow-up <small>Optional. Describe what to check on a repeat visit.</small>
                  <textarea name="follow_up" rows={2} maxLength={500} /></label>
              </details>
              <label className="check"><input type="checkbox" name="standardized_complete" required /> I reviewed the complete checklist.</label>
              <button>{busy ? "Working…" : `Save ${source} survey`}</button>
            </fieldset>
          </form>
          {error && <p role="alert" className="error">{error}</p>}
        </section>
        <section className="review" aria-labelledby="survey-results-heading">
          <h3 id="survey-results-heading">Survey results</h3>
          {history.length > 0 && <div className="survey-history">
            {history.map(item => <button type="button" className="secondary" key={item.request_id} disabled={busy}
              onClick={() => open(item.request_id)}>{item.observed_on} · {item.site}</button>)}
          </div>}
          {report ? <div aria-live="polite">
            <p>{report.survey.site} · {report.survey.observed_on} · {report.survey.duration_minutes} min</p>
            <dl className="stats overview-counts">
              <div><dt>Birds counted</dt><dd>{report.summary.confirmed_records}</dd></div>
              <div><dt>Different species</dt><dd>{report.summary.richness}</dd></div>
            </dl>
            <details className="metric-details">
              <summary>Diversity measures and what they mean</summary>
              <dl className="stats">
                {metrics.slice(2).map(([metric, label, description]) => <div key={metric}>
                  <dt>{label}</dt><dd>{measured(report.summary[metric])}<small>{description}</small></dd>
                </div>)}
              </dl>
              <p className="note">A dash means the checklist has too few counts to calculate that measure.</p>
            </details>
            <section className="survey-impact" aria-labelledby="survey-impact-heading">
              <h4 id="survey-impact-heading">Environmental impact and follow-up</h4>
              <p>{impactContext(report)} {impactEvidence}</p>
              {(report.survey.habitat_notes || report.survey.follow_up) && <dl className="impact-notes">
                {report.survey.habitat_notes && <><dt>Habitat observations</dt><dd>{report.survey.habitat_notes}</dd></>}
                {report.survey.follow_up && <><dt>Suggested follow-up</dt><dd>{report.survey.follow_up}</dd></>}
              </dl>}
              <ul>{targets.map(target => <li key={target.id}><a href={target.link}>SDG {target.id}</a> {target.purpose}</li>)}</ul>
            </section>
            <button type="button" onClick={() => exportReport(report)}>Download survey report</button>
          </div> : <p>Save or open a survey to see the report.</p>}
        </section>
      </div>
    </section>
  );
}
