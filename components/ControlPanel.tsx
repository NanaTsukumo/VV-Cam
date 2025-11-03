
import React from 'react';
import { VirtualCameraType } from '../types';

interface ControlPanelProps {
  isCapturing: boolean;
  isAnalyzing: boolean;
  cameraType: VirtualCameraType;
  onCameraTypeChange: (type: VirtualCameraType) => void;
  onStartCapture: () => void;
  onStopCapture: () => void;
  onAnalyzeFrame: () => void;
}

const baseButtonClass = "w-full sm:w-auto flex-1 text-center sm:flex-initial justify-center inline-flex items-center px-6 py-3 border border-transparent text-base font-medium rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-offset-gray-900 transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed";
const primaryButtonClass = `${baseButtonClass} text-white bg-indigo-600 hover:bg-indigo-700 focus:ring-indigo-500`;
const secondaryButtonClass = `${baseButtonClass} text-indigo-300 bg-indigo-900/50 hover:bg-indigo-900/80 focus:ring-indigo-500`;
const dangerButtonClass = `${baseButtonClass} text-white bg-red-600 hover:bg-red-700 focus:ring-red-500`;

const CameraTypeSelector: React.FC<{
  cameraType: VirtualCameraType;
  onCameraTypeChange: (type: VirtualCameraType) => void;
  disabled: boolean;
}> = ({ cameraType, onCameraTypeChange, disabled }) => {
  const selectedClass = "bg-indigo-600 text-white";
  const unselectedClass = "bg-gray-700 hover:bg-gray-600 text-gray-300";

  return (
    <div className="flex rounded-md shadow-sm" role="group">
      <button
        type="button"
        onClick={() => onCameraTypeChange(VirtualCameraType.WINDOW)}
        disabled={disabled}
        className={`px-4 py-2 text-sm font-medium rounded-l-md transition-colors ${cameraType === VirtualCameraType.WINDOW ? selectedClass : unselectedClass}`}
      >
        Capture Window
      </button>
      <button
        type="button"
        onClick={() => onCameraTypeChange(VirtualCameraType.SCREEN)}
        disabled={disabled}
        className={`px-4 py-2 text-sm font-medium rounded-r-md transition-colors ${cameraType === VirtualCameraType.SCREEN ? selectedClass : unselectedClass}`}
      >
        Capture Screen
      </button>
    </div>
  );
};

export const ControlPanel: React.FC<ControlPanelProps> = ({
  isCapturing,
  isAnalyzing,
  cameraType,
  onCameraTypeChange,
  onStartCapture,
  onStopCapture,
  onAnalyzeFrame,
}) => {
  return (
    <div className="bg-gray-800/50 p-4 sm:p-6 rounded-lg border border-gray-700 flex flex-col sm:flex-row flex-wrap items-center justify-between gap-4">
      <div className="flex flex-col sm:flex-row items-center gap-4">
        <CameraTypeSelector cameraType={cameraType} onCameraTypeChange={onCameraTypeChange} disabled={isCapturing} />
        {!isCapturing ? (
          <button onClick={onStartCapture} className={primaryButtonClass}>Start Capture</button>
        ) : (
          <button onClick={onStopCapture} className={dangerButtonClass}>Stop Capture</button>
        )}
      </div>
      <button
        onClick={onAnalyzeFrame}
        disabled={!isCapturing || isAnalyzing}
        className={secondaryButtonClass}
      >
        {isAnalyzing ? (
            <>
                <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                Analyzing...
            </>
        ) : 'Analyze Frame with AI'}
      </button>
    </div>
  );
};
