
export const imageToBase64 = (videoElement: HTMLVideoElement): Promise<string | null> => {
  return new Promise((resolve) => {
    if (!videoElement) {
      resolve(null);
      return;
    }

    const canvas = document.createElement('canvas');
    canvas.width = videoElement.videoWidth;
    canvas.height = videoElement.videoHeight;
    const ctx = canvas.getContext('2d');

    if (!ctx) {
      resolve(null);
      return;
    }

    ctx.drawImage(videoElement, 0, 0, canvas.width, canvas.height);
    const dataUrl = canvas.toDataURL('image/jpeg', 0.9); // 90% quality
    
    // Remove the prefix "data:image/jpeg;base64,"
    const base64 = dataUrl.split(',')[1];
    resolve(base64);
  });
};
