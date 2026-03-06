import { ChevronDown, ChevronUp, ShieldCheck, ShieldAlert, BadgeInfo, ExternalLink } from "lucide-react";
import { useState } from "react";

interface Evidence {
    text: string;
    source: string;
    url: string;
    similarity_score: number;
}

interface ClaimResult {
    claim: string;
    status: string;
    confidence: number;
    evidence: Evidence[];
    explanation: string;
    truth_score: number;
    highlight_color: string;
}

interface ClaimResultsProps {
    claims: ClaimResult[];
}

function ClaimCard({ claim }: { claim: ClaimResult }) {
    const [expanded, setExpanded] = useState(false);

    // Styling based on status
    const bgColors = {
        green: "bg-green-500/10 border-green-500/30",
        red: "bg-red-500/10 border-red-500/30",
        yellow: "bg-yellow-500/10 border-yellow-500/30",
    };

    const textColors = {
        green: "text-green-400",
        red: "text-red-400",
        yellow: "text-yellow-400",
    };

    const Icons = {
        green: <ShieldCheck className="w-5 h-5 text-green-400" />,
        red: <ShieldAlert className="w-5 h-5 text-red-400" />,
        yellow: <BadgeInfo className="w-5 h-5 text-yellow-400" />,
    };

    const colorKey = claim.highlight_color as keyof typeof bgColors;

    return (
        <div className={`rounded-xl border backdrop-blur-md p-4 mb-4 transition-all duration-300 ${bgColors[colorKey]}`}>
            <div className="flex items-start justify-between cursor-pointer w-full" onClick={() => setExpanded(!expanded)}>
                <div className="flex gap-3 items-start flex-1 pr-4">
                    <div className="mt-1 flex-shrink-0">{Icons[colorKey]}</div>
                    <div className="flex-1 w-full">
                        <p className="text-gray-200 text-lg leading-relaxed break-words">{claim.claim}</p>
                        <div className="flex items-center gap-4 mt-2 text-sm text-gray-400 font-mono flex-wrap">
                            <span className={`px-2 py-0.5 rounded-full ${bgColors[colorKey]} ${textColors[colorKey]}`}>
                                {claim.status.toUpperCase()}
                            </span>
                            <span>Truth Score: {(claim.truth_score * 100).toFixed(1)}%</span>
                        </div>
                    </div>
                </div>
                <button className="p-2 flex-shrink-0 hover:bg-white/10 rounded-full transition-colors text-gray-400 self-start">
                    {expanded ? <ChevronUp className="w-5 h-5" /> : <ChevronDown className="w-5 h-5" />}
                </button>
            </div>

            {/* Expandable Evidence Section */}
            {expanded && (
                <div className="mt-4 pt-4 border-t border-white/10 animate-in slide-in-from-top-2 opacity-0 fade-in duration-200 fill-mode-forwards">

                    {claim.explanation && claim.explanation !== "No explanation generated." && (
                        <div className="mb-4 bg-indigo-500/10 border border-indigo-500/20 rounded-lg p-3">
                            <h4 className="text-xs font-semibold text-indigo-300 mb-1 uppercase tracking-wider">AI Explanation</h4>
                            <p className="text-gray-200 text-sm leading-relaxed">{claim.explanation}</p>
                        </div>
                    )}

                    <h4 className="text-sm font-semibold text-gray-300 mb-3 uppercase tracking-wider">Supporting Evidence</h4>
                    {claim.evidence.length === 0 ? (
                        <p className="text-gray-500 text-sm italic">No relevant evidence retrieved.</p>
                    ) : (
                        <div className="space-y-3">
                            {claim.evidence.map((ev, idx) => (
                                <div key={idx} className="bg-black/30 rounded-lg p-3 text-sm flex flex-col gap-2 border border-white/5 relative group">
                                    <p className="text-gray-300 pr-6">"{ev.text}"</p>

                                    {ev.url && (
                                        <a href={ev.url} target="_blank" rel="noopener noreferrer" className="absolute top-3 right-3 text-gray-500 hover:text-blue-400 transition-colors opacity-0 group-hover:opacity-100">
                                            <ExternalLink className="w-4 h-4" />
                                        </a>
                                    )}

                                    <div className="flex justify-between items-center text-xs text-gray-500 mt-1">
                                        <span className="flex items-center gap-1 font-mono bg-white/5 px-2 py-1 rounded">
                                            <span className="w-2 h-2 rounded-full bg-blue-500"></span>
                                            {ev.source}
                                        </span>
                                        <span>Relevance: {(ev.similarity_score * 100).toFixed(1)}%</span>
                                    </div>
                                </div>
                            ))}
                        </div>
                    )}
                </div>
            )}
        </div>
    );
}

export default function ClaimResults({ claims }: ClaimResultsProps) {
    if (!claims || claims.length === 0) return null;

    return (
        <div className="w-full max-w-4xl mx-auto mt-8">
            <h3 className="text-xl font-medium text-white mb-6 flex items-center gap-2">
                <span className="w-8 h-8 rounded-lg bg-gradient-to-br from-indigo-500 to-purple-500 flex items-center justify-center text-sm font-bold shadow-lg">
                    {claims.length}
                </span>
                Claims Audited
            </h3>
            <div className="space-y-2">
                {claims.map((claim, idx) => (
                    <ClaimCard key={idx} claim={claim} />
                ))}
            </div>
        </div>
    );
}
