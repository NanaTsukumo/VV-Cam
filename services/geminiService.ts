
import { GoogleGenAI } from "@google/genai";

if (!process.env.API_KEY) {
  console.warn(
    "API_KEY environment variable not set. AI features will not work."
  );
}

const ai = new GoogleGenAI({ apiKey: process.env.API_KEY! });

export async function analyzeFrame(base64Image: string): Promise<string> {
   if (!process.env.API_KEY) {
    throw new Error("Gemini API key is not configured.");
  }
  
  try {
    const imagePart = {
      inlineData: {
        mimeType: 'image/jpeg',
        data: base64Image,
      },
    };
    const textPart = {
      text: "Analyze this image from a screen capture. Describe the contents, identify any visible applications or text, and summarize what the user is likely doing. Be concise and informative."
    };

    const response = await ai.models.generateContent({
      model: 'gemini-2.5-flash-image', 
      contents: { parts: [imagePart, textPart] },
    });
    
    return response.text;

  } catch (error) {
    console.error("Error calling Gemini API:", error);
    throw new Error("The AI model failed to process the request. Please check your API key and network connection.");
  }
}
