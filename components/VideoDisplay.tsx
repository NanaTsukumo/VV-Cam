
import React, { useEffect, useRef, useImperativeHandle, forwardRef } from 'react';

interface VideoDisplayProps {
  stream: MediaStream | null;
}

const Placeholder = () => (
  <div className="w-full h-full flex flex-col items-center justify-center bg-black/30 rounded-lg border-2 border-dashed border-gray-600">
    <svg xmlns="http://www.w3.org/2000/svg" className="h-16 w-16 text-gray-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 10l4.55a2 2 0 01.99 1.66V15a2 2 0 01-2 2H5a2 2 0 01-2-2V8a2 2 0 012-2h8.55a2 2 0 011.66.99L15 10zM15 10l-3 3m0 0l-3-3m3 3V3" />
    </svg>
    <p className="mt-4 text-gray-400">Your screen capture will appear here</p>
    <p className="text-sm text-gray-500">Click "Start Capture" to begin</p>
  </div>
);

export const VideoDisplay = forwardRef<HTMLVideoElement, VideoDisplayProps>(({ stream }, ref) => {
  const videoRef = useRef<HTMLVideoElement>(null);
  useImperativeHandle(ref, () => videoRef.current!);

  useEffect(() => {
    if (videoRef.current && stream) {
      videoRef.current.srcObject = stream;
      videoRef.current.play().catch(e => console.error("Video play failed:", e));
    }
  }, [stream]);

  return (
    <div className="w-full aspect-video bg-black rounded-lg shadow-lg overflow-hidden transition-all duration-300">
      {stream ? (
        <video ref={videoRef} className="w-full h-full object-contain" muted />
      ) : (
        <Placeholder />
      )}
    </div>
  );
});
