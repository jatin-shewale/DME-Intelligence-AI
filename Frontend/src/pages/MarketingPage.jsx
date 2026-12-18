import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  ArrowRight, BrainCircuit, CheckCircle2, FileCheck2, FolderHeart,
  Menu, ShieldCheck, X,
} from 'lucide-react'
import { useState } from 'react'
import { Button, Card } from '../components/ui'

const features = [
  ['Document intelligence', 'Upload, classify and extract structure from supported clinical documents.'],
  ['DME equipment', 'Identify likely equipment and catalog matches with reviewer confirmation.'],
  ['Evidence analysis', 'Trace findings to source documents and distinguish evidence from interpretation.'],
  ['Payer policy search', 'Retrieve policy passages with source, version and jurisdiction metadata.'],
  ['Human review', 'Keep consequential decisions with authenticated, audited human reviewers.'],
  ['Traceable reports', 'Export assessment packages that separate AI findings from human decisions.'],
]

export default function MarketingPage() {
  const [open, setOpen] = useState(false)
  return (
    <div className="marketing-page">
      <nav className="marketing-nav">
        <Link to="/" className="brand marketing-brand">
          <span className="brand-mark"><FolderHeart size={19} /></span>
          <span>DME <b>Intelligence AI</b></span>
        </Link>
        <button className="icon-button mobile-marketing-menu" onClick={() => setOpen((value) => !value)} aria-label="Toggle menu">
          {open ? <X size={20} /> : <Menu size={20} />}
        </button>
        <div className={open ? 'marketing-links open' : 'marketing-links'}>
          <a href="#features">Features</a>
          <a href="#workflow">How it works</a>
          <a href="#security">Security</a>
          <Link to="/login" className="nav-sign-in">Sign in</Link>
          <Link to="/register"><Button>Get started <ArrowRight size={16} /></Button></Link>
        </div>
      </nav>

      <main>
        <section className="hero-section">
          <div className="hero-grid" aria-hidden="true" />
          <div className="hero-particles" aria-hidden="true">
            {Array.from({ length: 16 }, (_, index) => (
              <span
                key={index}
                style={{
                  '--particle': index,
                  left: `${(index * 37) % 100}%`,
                  top: `${18 + ((index * 31) % 64)}%`,
                }}
              />
            ))}
          </div>
          <div className="hero-glow hero-glow-one" />
          <div className="hero-glow hero-glow-two" />
          <motion.div className="hero-copy" initial={{ opacity: 0, y: 18 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.6 }}>
            <span className="trust-label"><BrainCircuit size={15} /> Human-supervised document intelligence</span>
            <h1>Transform DME documentation into <span>intelligent decisions.</span></h1>
            <p>Analyze medical documentation, trace clinical evidence, retrieve payer policy passages, and route uncertain cases to authorized human reviewers.</p>
            <div className="hero-actions">
              <Link to="/register"><Button size="lg" icon={<ArrowRight size={17} />}>Get started</Button></Link>
              <a href="#features"><Button variant="secondary" size="lg">Explore platform</Button></a>
            </div>
          </motion.div>

          <motion.div className="hero-preview" initial={{ opacity: 0, y: 28, scale: 0.98 }} animate={{ opacity: 1, y: 0, scale: 1 }} transition={{ delay: 0.15, duration: 0.7 }}>
            <div className="preview-window">
              <div className="preview-bar"><i /><i /><i /><span>DME Case Intelligence</span></div>
              <div className="preview-body">
                <aside><div /><div /><div /><div /></aside>
                <div className="preview-content">
                  <div className="preview-heading"><div><small>Case SYNTH-001</small><strong>CPAP documentation review</strong></div><span>Needs review</span></div>
                  <div className="preview-grid">
                    <Card className="preview-card"><FileCheck2 size={18} /><small>Documents</small><strong>4 processed</strong></Card>
                    <Card className="preview-card"><BrainCircuit size={18} /><small>AI agents</small><strong>10 available</strong></Card>
                    <Card className="preview-card"><ShieldCheck size={18} /><small>Human status</small><strong>Pending</strong></Card>
                  </div>
                  <div className="preview-evidence">
                    <div><CheckCircle2 size={16} /><span><strong>Prescriber order</strong><small>Found on page 2</small></span></div>
                    <div><CheckCircle2 size={16} /><span><strong>Sleep study</strong><small>Found on page 4</small></span></div>
                  </div>
                </div>
              </div>
            </div>
          </motion.div>
        </section>

        <section className="demo-metrics">
          <div><strong>50</strong><span>Demo documents</span></div>
          <div><strong>10</strong><span>AI agent components</span></div>
          <div><strong>3</strong><span>Policy fixture types</span></div>
          <div><strong>30</strong><span>Demo DME cases</span></div>
          <small>All figures are demonstration data, not production usage claims.</small>
        </section>

        <section className="marketing-section" id="features">
          <div className="section-heading"><span>Platform capabilities</span><h2>Built for traceable DME operations</h2><p>Connected modules keep evidence, policy references and human decisions visible throughout the workflow.</p></div>
          <div className="feature-grid">
            {features.map(([title, description], index) => (
              <motion.div key={title} initial={{ opacity: 0, y: 12 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }} transition={{ delay: index * 0.05 }}>
                <Card className="feature-card"><span className="feature-icon"><FolderHeart size={20} /></span><h3>{title}</h3><p>{description}</p></Card>
              </motion.div>
            ))}
          </div>
        </section>

        <section className="marketing-section workflow-section" id="workflow">
          <div className="section-heading"><span>End-to-end workflow</span><h2>From document upload to human approval</h2></div>
          <div className="workflow-track">
            {['Upload', 'OCR', 'Classify', 'Extract', 'Identify', 'Analyze', 'Retrieve policy', 'Human review', 'Report'].map((step, index) => (
              <div className="workflow-step" key={step}><span>{index + 1}</span><strong>{step}</strong>{index < 8 && <i />}</div>
            ))}
          </div>
        </section>

        <section className="marketing-section security-section" id="security">
          <div className="security-copy"><span>Security and oversight</span><h2>Human-controlled by design</h2><p>Tenant isolation, authentication, audit events and protected document storage provide a controlled foundation for DME workflows.</p></div>
          <div className="security-list">
            {['Role-based access', 'Organization tenant isolation', 'JWT authentication', 'Audit trails', 'Controlled provider integrations', 'Human approval and review'].map((item) => (
              <div key={item}><CheckCircle2 size={17} /> {item}</div>
            ))}
          </div>
          <p className="security-disclaimer">DME Intelligence AI is not represented as HIPAA compliant or certified, or as an official coverage determination.</p>
        </section>

        <section className="marketing-cta">
          <h2>Make DME documentation intelligence-driven.</h2>
          <Link to="/register"><Button size="lg" icon={<ArrowRight size={17} />}>Start your workspace</Button></Link>
        </section>
      </main>

      <footer className="marketing-footer">
        <div className="brand"><span className="brand-mark"><FolderHeart size={19} /></span><span>DME <b>Intelligence AI</b></span></div>
        <div><Link to="/features">Features</Link><Link to="/security">Security</Link><Link to="/login">Sign in</Link></div>
        <small>© 2026 DME Intelligence AI</small>
      </footer>
    </div>
  )
}
