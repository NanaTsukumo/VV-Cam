
import React, { useState, useCallback, useRef } from 'react';
import { Header } from './components/Header';
import { ControlPanel } from './components/ControlPanel';
import { VideoDisplay } from './components/VideoDisplay';
import { AnalysisResult } from './components/AnalysisResult';
import { useVirtualCamera } from './hooks/useVirtualCamera';
import { analyzeFrame } from './services/geminiService';
import { VirtualCameraType } from './types';
import { imageToBase64 } from './utils/image';

function App() {
  const [cameraType, setCameraType] = useState<VirtualCameraType>(VirtualCameraType.WINDOW);
  const [analysisResult, setAnalysisResult] = useState<string | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState<boolean>(false);
  const [appError, setAppError] = useState<string | null>(null);
  
  const videoRef = useRef<HTMLVideoElement>(null);

  const { stream, error: captureError, startCapture, stopCapture } = useVirtualCamera();
  const isCapturing = stream !== null;

  const handleStartCapture = useCallback(() => {
    setAppError(null);
    setAnalysisResult(null);
    startCapture(cameraType);
  }, [cameraType, startCapture]);

  const handleStopCapture = useCallback(() => {
    stopCapture();
    setAnalysisResult(null);
  }, [stopCapture]);

  const handleAnalyzeFrame = useCallback(async () => {
    if (!videoRef.current || !stream) {
      setAppError("Cannot analyze: No active video stream.");
      return;
    }

    setIsAnalyzing(true);
    setAnalysisResult(null);
    setAppError(null);

    try {
      const base64Image = await imageToBase64(videoRef.current);
      if (!base64Image) {
        throw new Error("Could not capture frame from video.");
      }
      const description = await analyzeFrame(base64Image);
      setAnalysisResult(description);
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : "An unknown error occurred during analysis.";
      console.error("Analysis Error:", errorMessage);
      setAppError(`AI Analysis Failed: ${errorMessage}`);
    } finally {
      setIsAnalyzing(false);
    }
  }, [stream]);
  
  const currentError = appError || captureError;

  return (
    <div className="min-h-screen bg-gray-900 text-gray-200 flex flex-col items-center p-4 sm:p-6 lg:p-8 font-sans">
      <div className="w-full max-w-7xl mx-auto">
        <Header />
        <main className="mt-8 grid grid-cols-1 lg:grid-cols-3 gap-8">
          <div className="lg:col-span-2 flex flex-col gap-6">
            <VideoDisplay ref={videoRef} stream={stream} />
            <ControlPanel
              isCapturing={isCapturing}
              isAnalyzing={isAnalyzing}
              cameraType={cameraType}
              onCameraTypeChange={setCameraType}
              onStartCapture={handleStartCapture}
              onStopCapture={handleStopCapture}
              onAnalyzeFrame={handleAnalyzeFrame}
            />
          </div>
          <div className="lg:col-span-1">
            <AnalysisResult
              result={analysisResult}
              isLoading={isAnalyzing}
            />
          </div>
        </main>
        {currentError && (
          <div
            className="fixed bottom-4 right-4 bg-red-800 text-white p-4 rounded-lg shadow-2xl max-w-sm animate-pulse"
            role="alert"
          >
            <p className="font-bold">Error</p>
            <p>{currentError}</p>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
