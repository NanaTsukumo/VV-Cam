
import { useState, useCallback } from 'react';
import { VirtualCameraType } from '../types';

export const useVirtualCamera = () => {
  const [stream, setStream] = useState<MediaStream | null>(null);
  const [error, setError] = useState<string | null>(null);

  const startCapture = useCallback(async (type: VirtualCameraType) => {
    setError(null);
    try {
      const mediaStream = await navigator.mediaDevices.getDisplayMedia({
        video: {
          displaySurface: type,
        },
        audio: false, // For simplicity, we are not capturing audio
      });

      // Add a listener to stop capture if the user uses browser controls
      mediaStream.getVideoTracks()[0].addEventListener('ended', () => {
        setStream(null);
      });
      
      setStream(mediaStream);
    } catch (err) {
      console.error("Error starting capture:", err);
      if (err instanceof Error) {
        if (err.name === 'NotAllowedError') {
          setError('Permission to capture screen was denied. Please allow screen sharing and try again.');
        } else {
          setError(`Failed to start capture: ${err.message}`);
        }
      } else {
        setError('An unknown error occurred while starting capture.');
      }
      setStream(null);
    }
  }, []);

  const stopCapture = useCallback(() => {
    if (stream) {
      stream.getTracks().forEach(track => track.stop());
      setStream(null);
      setError(null);
    }
  }, [stream]);

  return { stream, error, startCapture, stopCapture };
};
