interface ReliabilityGaugeProps {
    score: number;
}

export default function ReliabilityGauge({ score }: ReliabilityGaugeProps) {
    // Score is between 0 and 1
    const percentage = Math.round(score * 100);

    let color = "from-green-500 to-emerald-400";
    let textColor = "text-green-400";
    let label = "Highly Reliable";

    if (percentage < 40) {
        color = "from-red-500 to-rose-400";
        textColor = "text-red-400";
        label = "High Hallucination Risk";
    } else if (percentage < 75) {
        color = "from-yellow-500 to-amber-400";
        textColor = "text-yellow-400";
        label = "Mixed Reliability";
    }

    return (
        <div className="flex flex-col items-center justify-center p-8 backdrop-blur-xl bg-white/5 border border-white/10 rounded-2xl shadow-2xl relative overflow-hidden group w-full max-w-sm mx-auto">
            {/* Background glow */}
            <div className={`absolute -inset-10 bg-gradient-to-b ${color} opacity-10 blur-3xl rounded-full group-hover:opacity-20 transition-opacity duration-1000`}></div>

            <div className="relative z-10 flex flex-col items-center">
                <h3 className="text-gray-400 text-sm font-semibold uppercase tracking-widest mb-2">Overall Reliability</h3>
                <div className="flex items-baseline gap-1">
                    <span className={`text-6xl font-black tracking-tighter bg-clip-text text-transparent bg-gradient-to-r ${color}`}>
                        {percentage}
                    </span>
                    <span className={`text-2xl font-bold ${textColor}`}>%</span>
                </div>
                <div className={`mt-3 px-4 py-1.5 rounded-full bg-white/5 border border-white/10 text-sm font-medium ${textColor}`}>
                    {label}
                </div>
            </div>
        </div>
    );
}
