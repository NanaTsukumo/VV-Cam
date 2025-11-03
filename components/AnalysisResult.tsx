
import React from 'react';

interface AnalysisResultProps {
  result: string | null;
  isLoading: boolean;
}

const SkeletonLoader = () => (
    <div className="space-y-4 animate-pulse">
        <div className="h-4 bg-gray-600 rounded w-3/4"></div>
        <div className="h-4 bg-gray-600 rounded"></div>
        <div className="h-4 bg-gray-600 rounded"></div>
        <div className="h-4 bg-gray-600 rounded w-5/6"></div>
    </div>
);

const Placeholder = () => (
    <div className="text-center text-gray-500">
        <svg xmlns="http://www.w3.org/2000/svg" className="mx-auto h-12 w-12" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
        </svg>
        <p className="mt-2">AI analysis of the frame will be displayed here.</p>
        <p className="text-sm">Capture a stream and click "Analyze Frame".</p>
    </div>
);


export const AnalysisResult: React.FC<AnalysisResultProps> = ({ result, isLoading }) => {
  return (
    <div className="bg-gray-800/50 p-6 rounded-lg border border-gray-700 h-full min-h-[200px] lg:min-h-0">
      <h2 className="text-xl font-bold text-gray-100 mb-4 border-b border-gray-700 pb-2">AI Vision Analysis</h2>
      <div className="prose prose-invert prose-sm max-w-none text-gray-300">
        {isLoading ? (
          <SkeletonLoader />
        ) : result ? (
          <p>{result}</p>
        ) : (
          <Placeholder />
        )}
      </div>
    </div>
  );
};
