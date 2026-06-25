import {
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  ClipboardList,
  Clock3,
  FileText,
  Gauge,
  GraduationCap,
  Languages,
  Loader2,
  MapPin,
  Plane,
  ShieldCheck,
  Sparkles,
  Target,
  UserRound,
} from "lucide-react";
import { useEffect, useMemo, useState } from "react";

import { analyzeOpportunity, getOpportunities } from "./api/client";
import heroImage from "./assets/greenlight-ai-hero.png";

const initialProfile = {
  country_region: "Palestine",
  age: "22",
  education_level: "Undergraduate student",
  field_of_interest: "renewable energy and data",
  skills: "Python, research, communication, Excel",
  language_level: "Intermediate English",
  available_documents: "CV, transcript, passport, motivation letter",
  can_travel: true,
  needs_funding: true,
  timeline_availability: "I can prepare documents this week and start within two months.",
  notes: "Interested in practical climate and youth programs.",
};

function App() {
  const [opportunities, setOpportunities] = useState([]);
  const [selectedId, setSelectedId] = useState("");
  const [customText, setCustomText] = useState("");
  const [profile, setProfile] = useState(initialProfile);
  const [result, setResult] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");
  const [loadError, setLoadError] = useState("");

  useEffect(() => {
    let isMounted = true;
    getOpportunities()
      .then((items) => {
        if (!isMounted) return;
        setOpportunities(items);
        setSelectedId(items[0]?.id || "");
      })
      .catch((err) => {
        if (isMounted) {
          setLoadError(err.message || "Could not load sample opportunities.");
        }
      });

    return () => {
      isMounted = false;
    };
  }, []);

  const selectedOpportunity = useMemo(
    () => opportunities.find((item) => item.id === selectedId),
    [opportunities, selectedId],
  );

  async function handleAnalyze(event) {
    event.preventDefault();
    setError("");
    setResult(null);

    const age = Number(profile.age);
    if (!Number.isInteger(age) || age < 13 || age > 80) {
      setError("Please enter a realistic age between 13 and 80.");
      return;
    }
    if (!customText.trim() && !selectedId) {
      setError("Select a sample opportunity or paste an opportunity text.");
      return;
    }

    const payload = {
      opportunity_id: customText.trim() ? undefined : selectedId,
      opportunity_text: customText.trim() || undefined,
      profile: {
        ...profile,
        age,
        skills: splitList(profile.skills),
        available_documents: splitList(profile.available_documents),
      },
    };

    setIsLoading(true);
    try {
      const report = await analyzeOpportunity(payload);
      setResult(report);
      window.setTimeout(() => {
        document.getElementById("results")?.scrollIntoView({ behavior: "smooth", block: "start" });
      }, 80);
    } catch (err) {
      setError(err.message || "Analysis failed. Please try again.");
    } finally {
      setIsLoading(false);
    }
  }

  function updateProfile(field, value) {
    setProfile((current) => ({ ...current, [field]: value }));
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <a className="brand" href="#tool" aria-label="GreenLight AI home">
          <span className="brand-mark">
            <Sparkles size={18} aria-hidden="true" />
          </span>
          <span>GreenLight AI</span>
        </a>
        <nav aria-label="Primary navigation">
          <a href="#tool">Analyze</a>
          <a href="#results">Report</a>
        </nav>
      </header>

      <section className="hero" style={{ backgroundImage: `url(${heroImage})` }}>
        <div className="hero-shade" />
        <div className="hero-content">
          <p className="eyebrow">Foras Khadra opportunity intelligence</p>
          <h1>GreenLight AI</h1>
          <p>
            A decision layer for scholarships, internships, grants, and youth programs. It helps
            users understand fit, urgency, missing requirements, and things to verify before applying.
          </p>
          <div className="hero-actions" aria-label="Analysis highlights">
            <span>
              <Target size={16} aria-hidden="true" />
              Fit decision
            </span>
            <span>
              <ShieldCheck size={16} aria-hidden="true" />
              Risk review
            </span>
            <span>
              <Clock3 size={16} aria-hidden="true" />
              Deadline signal
            </span>
          </div>
        </div>
      </section>

      <main>
        <form id="tool" className="tool-layout" onSubmit={handleAnalyze}>
          <section className="workspace" aria-labelledby="opportunity-heading">
            <div className="section-heading">
              <p className="eyebrow">Step 1</p>
              <h2 id="opportunity-heading">Choose or paste an opportunity</h2>
            </div>

            {loadError ? <StatusMessage type="error" message={loadError} /> : null}

            <div className="sample-grid">
              {opportunities.map((opportunity) => (
                <button
                  className={`sample-card ${selectedId === opportunity.id ? "is-selected" : ""}`}
                  key={opportunity.id}
                  type="button"
                  onClick={() => setSelectedId(opportunity.id)}
                  aria-pressed={selectedId === opportunity.id}
                >
                  <span className={`risk-dot risk-${opportunity.risk_hint.toLowerCase()}`} />
                  <span className="sample-title">{opportunity.title}</span>
                  <span className="sample-meta">
                    {opportunity.opportunity_type} · {opportunity.country_or_region}
                  </span>
                  <span className="sample-summary">{opportunity.summary}</span>
                </button>
              ))}
            </div>

            <label className="field-label" htmlFor="customText">
              Paste custom opportunity text
            </label>
            <textarea
              id="customText"
              value={customText}
              onChange={(event) => setCustomText(event.target.value)}
              placeholder="Paste a scholarship, internship, grant, fellowship, or training opportunity here. If this is filled, it will be analyzed instead of the selected sample."
              rows={8}
            />

            {selectedOpportunity && !customText.trim() ? (
              <div className="selected-preview">
                <FileText size={18} aria-hidden="true" />
                <span>
                  Selected sample: <strong>{selectedOpportunity.title}</strong>
                </span>
              </div>
            ) : null}
          </section>

          <aside className="profile-panel" aria-labelledby="profile-heading">
            <div className="section-heading">
              <p className="eyebrow">Step 2</p>
              <h2 id="profile-heading">Applicant profile</h2>
            </div>

            <div className="profile-grid">
              <TextInput
                icon={MapPin}
                label="Country or region"
                value={profile.country_region}
                onChange={(value) => updateProfile("country_region", value)}
              />
              <TextInput
                icon={UserRound}
                label="Age"
                type="number"
                value={profile.age}
                onChange={(value) => updateProfile("age", value)}
              />
              <TextInput
                icon={GraduationCap}
                label="Education level"
                value={profile.education_level}
                onChange={(value) => updateProfile("education_level", value)}
              />
              <TextInput
                icon={Target}
                label="Field of interest"
                value={profile.field_of_interest}
                onChange={(value) => updateProfile("field_of_interest", value)}
              />
              <TextInput
                icon={ClipboardList}
                label="Skills"
                value={profile.skills}
                onChange={(value) => updateProfile("skills", value)}
                hint="Comma-separated"
              />
              <TextInput
                icon={Languages}
                label="Language level"
                value={profile.language_level}
                onChange={(value) => updateProfile("language_level", value)}
              />
              <TextInput
                icon={FileText}
                label="Available documents"
                value={profile.available_documents}
                onChange={(value) => updateProfile("available_documents", value)}
                hint="Comma-separated"
              />
              <TextInput
                icon={Clock3}
                label="Timeline availability"
                value={profile.timeline_availability}
                onChange={(value) => updateProfile("timeline_availability", value)}
              />
            </div>

            <div className="toggle-row">
              <label>
                <input
                  type="checkbox"
                  checked={profile.can_travel}
                  onChange={(event) => updateProfile("can_travel", event.target.checked)}
                />
                <span>
                  <Plane size={17} aria-hidden="true" />
                  Can travel or relocate
                </span>
              </label>
              <label>
                <input
                  type="checkbox"
                  checked={profile.needs_funding}
                  onChange={(event) => updateProfile("needs_funding", event.target.checked)}
                />
                <span>
                  <ShieldCheck size={17} aria-hidden="true" />
                  Needs funding
                </span>
              </label>
            </div>

            <label className="field-label" htmlFor="notes">
              Notes
            </label>
            <textarea
              id="notes"
              value={profile.notes}
              onChange={(event) => updateProfile("notes", event.target.value)}
              rows={4}
              placeholder="Add goals, constraints, or context that should influence the decision."
            />

            {error ? <StatusMessage type="error" message={error} /> : null}

            <button className="analyze-button" type="submit" disabled={isLoading}>
              {isLoading ? (
                <Loader2 className="spin" size={18} aria-hidden="true" />
              ) : (
                <Sparkles size={18} aria-hidden="true" />
              )}
              {isLoading ? "Analyzing..." : "Analyze opportunity"}
            </button>
          </aside>
        </form>

        {result ? <ResultsDashboard report={result} /> : null}
      </main>
    </div>
  );
}

function TextInput({ icon: Icon, label, value, onChange, type = "text", hint }) {
  const id = label.toLowerCase().replaceAll(" ", "-");
  return (
    <label className="text-input" htmlFor={id}>
      <span>
        <Icon size={16} aria-hidden="true" />
        {label}
      </span>
      <input
        id={id}
        type={type}
        value={value}
        onChange={(event) => onChange(event.target.value)}
        required
      />
      {hint ? <small>{hint}</small> : null}
    </label>
  );
}

function ResultsDashboard({ report }) {
  return (
    <section id="results" className="results" aria-labelledby="results-heading">
      <div className="results-header">
        <div>
          <p className="eyebrow">Decision report</p>
          <h2 id="results-heading">{report.decision}</h2>
          <p>{report.opportunity_summary}</p>
        </div>
        <DecisionBadge decision={report.decision} />
      </div>

      <div className="metric-grid" aria-label="Analysis metrics">
        <Metric icon={Gauge} label="Fit score" value={`${report.fit_score}/100`} tone={scoreTone(report.fit_score)} />
        <Metric icon={CheckCircle2} label="Confidence" value={`${report.confidence}%`} tone="blue" />
        <Metric icon={Clock3} label="Urgency" value={report.urgency} tone={levelTone(report.urgency)} />
        <Metric icon={ShieldCheck} label="Risk level" value={report.risk_level} tone={levelTone(report.risk_level)} />
      </div>

      <div className="report-grid">
        <ReportSection title="Eligibility analysis" icon={Target}>
          <p>{report.eligibility_analysis}</p>
        </ReportSection>
        <ReportSection title="Deadline" icon={Clock3}>
          <p>{report.deadline_analysis}</p>
        </ReportSection>
        <ReportSection title="Why this may fit" icon={CheckCircle2}>
          <BulletList items={report.fit_reasons} />
        </ReportSection>
        <ReportSection title="Concerns" icon={AlertTriangle}>
          <BulletList items={report.concerns} />
        </ReportSection>
        <ReportSection title="Missing requirements" icon={ClipboardList}>
          <BulletList items={report.missing_requirements} />
        </ReportSection>
        <ReportSection title="Potential red flags" icon={ShieldCheck}>
          <BulletList items={report.potential_red_flags} />
        </ReportSection>
        <ReportSection title="Application checklist" icon={FileText}>
          <BulletList items={report.application_checklist} />
        </ReportSection>
        <ReportSection title="Action plan" icon={ArrowRight}>
          <BulletList items={report.action_plan} />
        </ReportSection>
      </div>

      <section className="score-strip" aria-labelledby="score-breakdown-heading">
        <div className="section-heading">
          <p className="eyebrow">Signals</p>
          <h2 id="score-breakdown-heading">Score breakdown</h2>
        </div>
        <div className="signal-grid">
          {report.score_breakdown.map((item) => (
            <div className={`signal signal-${item.impact}`} key={`${item.label}-${item.detail}`}>
              <strong>{item.label}</strong>
              <span>{item.detail}</span>
            </div>
          ))}
        </div>
      </section>

      <div className="responsible-note">
        <ShieldCheck size={18} aria-hidden="true" />
        <span>{report.responsible_ai_note}</span>
      </div>
      <p className="mode-note">{report.analysis_notes}</p>
    </section>
  );
}

function DecisionBadge({ decision }) {
  return <span className={`decision-badge decision-${slug(decision)}`}>{decision}</span>;
}

function Metric({ icon: Icon, label, value, tone }) {
  return (
    <div className={`metric metric-${tone}`}>
      <Icon size={20} aria-hidden="true" />
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

function ReportSection({ title, icon: Icon, children }) {
  return (
    <section className="report-section">
      <h3>
        <Icon size={18} aria-hidden="true" />
        {title}
      </h3>
      {children}
    </section>
  );
}

function BulletList({ items }) {
  return (
    <ul>
      {items.map((item) => (
        <li key={item}>{item}</li>
      ))}
    </ul>
  );
}

function StatusMessage({ type, message }) {
  return <p className={`status-message status-${type}`}>{message}</p>;
}

function splitList(value) {
  return value
    .split(",")
    .map((item) => item.trim())
    .filter(Boolean);
}

function slug(value) {
  return value.toLowerCase().replaceAll(" ", "-");
}

function levelTone(level) {
  if (level === "High") return "red";
  if (level === "Medium") return "amber";
  if (level === "Low") return "green";
  return "gray";
}

function scoreTone(score) {
  if (score >= 74) return "green";
  if (score >= 50) return "amber";
  return "red";
}

export default App;

