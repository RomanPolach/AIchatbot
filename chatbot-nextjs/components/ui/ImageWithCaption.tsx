import React from 'react';

interface ImageWithCaptionProps {
  src: string;
  caption?: string;
}

export const ImageWithCaption: React.FC<ImageWithCaptionProps> = ({ src, caption }) => (
  <div className="my-4">
    <img src={src} alt={caption || 'Document page'} className="max-w-full h-auto rounded-lg shadow-md" />
    {caption && <p className="text-sm text-gray-600 mt-2 text-center">{caption}</p>}
  </div>
);
