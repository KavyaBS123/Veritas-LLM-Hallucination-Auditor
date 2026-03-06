"use client";

import { useState } from "react";
import axios from "axios";
import AuditForm from "@/components/AuditForm";
import ClaimResults from "@/components/ClaimResults";
import ReliabilityGauge from "@/components/ReliabilityGauge";

export default function Home() {
  const [isLoading, setIsLoading] = useState(false);
  const [results, setResults] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  const handleAudit = async (text: string) => {
    setIsLoading(true);
    setError(null);
    setResults(null);

    try {
      // In production, use env variable. For local dev, hardcoded to 8000.
      const response = await axios.post("http://127.0.0.1:8000/audit", { text });
      setResults(response.data);
    } catch (err: any) {
      console.error(err);
      setError("Failed to connect to Veritas backend. Ensure the API is running.");
    } finally {
      setIsLoading(false);
    }
  };

  const handleAuditFile = async (file: File) => {
    setIsLoading(true);
    setError(null);
    setResults(null);

    try {
      const formData = new FormData();
      formData.append("file", file);

      const response = await axios.post("http://127.0.0.1:8000/audit/file", formData, {
        headers: { "Content-Type": "multipart/form-data" }
      });
      setResults(response.data);
    } catch (err: any) {
      console.error(err);
      setError("Failed to upload file or connect to Veritas backend. Ensure the API is running.");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <main className="min-h-screen bg-neutral-950 bg-[radial-gradient(ellipse_80%_80%_at_50%_-20%,rgba(120,119,198,0.3),rgba(255,255,255,0))] text-white font-sans selection:bg-indigo-500/30">

      <div className="container mx-auto px-4 py-16">

        {/* Header */}
        <div className="text-center mb-16 space-y-4">
          <div className="inline-block relative">
            <div className="absolute inset-0 bg-blue-500 blur-3xl opacity-20 rounded-full"></div>
            <h1 className="text-6xl md:text-7xl font-extrabold tracking-tight relative z-10 bg-clip-text text-transparent bg-gradient-to-br from-white via-white to-gray-500">
              Veritas
            </h1>
          </div>
          <p className="text-xl md:text-2xl text-gray-400 font-light max-w-2xl mx-auto">
            The intelligent middleware for auditing LLM hallucinations with independent evidence retrieval.
          </p>
        </div>

        {/* Audit Form Section */}
        <section className="mb-16">
          <AuditForm onAudit={handleAudit} onAuditFile={handleAuditFile} isLoading={isLoading} />
        </section>

        {/* Error Handling */}
        {error && (
          <div className="max-w-4xl mx-auto mb-8 p-4 bg-red-500/10 border border-red-500/50 rounded-xl text-red-400 text-center">
            {error}
          </div>
        )}

        {/* Results Section */}
        {results && (
          <section className="animate-in fade-in slide-in-from-bottom-8 duration-700">
            <div className="grid grid-cols-1 md:grid-cols-12 gap-8 max-w-6xl mx-auto items-start">
              {/* Reliability Gauge (Sidebar on Desktop) */}
              <div className="md:col-span-4 lg:col-span-3">
                <div className="sticky top-8">
                  <ReliabilityGauge score={results.overall_reliability} />
                </div>
              </div>

              {/* Claims Breakdown */}
              <div className="md:col-span-8 lg:col-span-9">
                <ClaimResults claims={results.claims} />
              </div>
            </div>
          </section>
        )}

      </div>
    </main>
  );
}
