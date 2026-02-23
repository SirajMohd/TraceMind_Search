"use client";
import { useState, FormEvent } from 'react';

// 1. Define types for our data
interface JiraResponse {
  success: boolean;
  ticketKey?: string;
  analysis?: string;
  error?: string;
}

export default function Home() {
  // Added clientId state
  const [clientId, setClientId] = useState('');
  const [summary, setSummary] = useState('');
  const [description, setDescription] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<JiraResponse | null>(null);

  // 2. ID Generator Utility
  const generateIncidentId = () => {
    const timestamp = Date.now().toString(36).toUpperCase();
    const random = Math.random().toString(36).substring(2, 5).toUpperCase();
    return `EAD-${timestamp}-${random}`;
  };
  
  const [incidentId] = useState(generateIncidentId()); // Unique ID for correlation

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setResult(null);

    try {
      const res = await fetch('/api/jira', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          summary,
          // We pass the clientId explicitly, but also prepend it to the description
          // just in case your backend regex needs a fallback!
          description: `Client ID: ${clientId}\n\nIncident ID: ${incidentId}\n\n${description}`,
          incidentId: incidentId,
          clientId: clientId // Passed down for your API to map to customfield_10119
        })
      });

      const data: JiraResponse = await res.json();
      setResult(data);
      
      // Optional: Clear form on success
      if(data.success) {
          setClientId('');
          setSummary('');
          setDescription('');
      }
      
    } catch (err) {
      setResult({ success: false, error: "Failed to connect to local API" });
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="min-h-screen bg-slate-50 p-6 sm:p-12 font-sans">
      <div className="max-w-2xl mx-auto bg-white rounded-2xl shadow-xl border border-slate-200 overflow-hidden">
        <div className="bg-slate-900 p-6">
          <h1 className="text-white text-xl font-bold flex items-center gap-2">
            <span>🛡️</span> Incident Reporter
          </h1>
        </div>

        <form onSubmit={handleSubmit} className="p-8 space-y-6">
          
          {/* NEW FIELD: Client ID */}
          <div className="space-y-2">
            <label className="text-sm font-semibold text-slate-700">Client ID</label>
            <input
              required
              className="w-full px-4 py-2 rounded-lg border border-slate-300 focus:ring-2 focus:ring-blue-500 outline-none transition uppercase"
              placeholder="e.g., CUST-90210"
              value={clientId}
              onChange={(e) => setClientId(e.target.value)}
            />
          </div>

          <div className="space-y-2">
            <label className="text-sm font-semibold text-slate-700">Incident Summary</label>
            <input
              required
              className="w-full px-4 py-2 rounded-lg border border-slate-300 focus:ring-2 focus:ring-blue-500 outline-none transition"
              placeholder="Brief title of the issue"
              value={summary}
              onChange={(e) => setSummary(e.target.value)}
            />
          </div>

          <div className="space-y-2">
            <label className="text-sm font-semibold text-slate-700">Full Description</label>
            <textarea
              required
              rows={4}
              className="w-full px-4 py-2 rounded-lg border border-slate-300 focus:ring-2 focus:ring-blue-500 outline-none transition"
              placeholder="Paste logs or error details here..."
              value={description}
              onChange={(e) => setDescription(e.target.value)}
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full bg-blue-600 hover:bg-blue-700 text-white font-bold py-3 px-6 rounded-lg shadow-lg transition transform active:scale-95 disabled:bg-slate-400 disabled:transform-none"
          >
            {loading ? "Analyzing & Creating Ticket..." : "Fire Incident Ticket"}
          </button>
        </form>

        {result && (
          <div className={`m-8 mt-0 p-5 rounded-xl border ${result.success ? 'bg-emerald-50 border-emerald-200' : 'bg-rose-50 border-rose-200'}`}>
            <div className="flex justify-between items-start mb-2">
              <span className={`text-sm font-bold uppercase tracking-wider ${result.success ? 'text-emerald-700' : 'text-rose-700'}`}>
                {result.success ? 'Success' : 'Process Error'}
              </span>
              {result.ticketKey && (
                <span className="bg-white px-2 py-1 rounded text-xs font-mono font-bold shadow-sm border">
                  {result.ticketKey}
                </span>
              )}
            </div>
            <p className="text-sm text-slate-800 font-medium">{result.error || "Incident successfully pushed to Jira."}</p>
            {result.analysis && (
              <div className="mt-4 p-3 bg-white/50 rounded-lg border border-emerald-100">
                <span className="text-[10px] font-bold text-emerald-600 uppercase">Agent Analysis:</span>
                <p className="text-sm italic text-slate-600">"{result.analysis}"</p>
              </div>
            )}
          </div>
        )}
      </div>
    </main>
  );
}