import React from 'react';
import { ScreenId } from '../types';

interface FooterProps {
  onQuickNav?: (screen: ScreenId) => void;
}

export const Footer: React.FC<FooterProps> = ({ onQuickNav }) => {
  return (
    <footer className="flex flex-col sm:flex-row justify-between items-center w-full px-4 sm:px-6 py-2 border-t border-[#c7c4d7] bg-[#eff4ff] mt-auto text-xs text-[#565e74] gap-2">
      <div className="flex items-center gap-2 text-center sm:text-left text-[#464554]">
        <span>
          Team Nirbhay | Smart India Hackathon 2026 | Problem Statement #26009 | Prototype demonstration | Demonstration dataset | Human review required
        </span>
      </div>
      <div className="flex items-center space-x-3 shrink-0">
        <button
          onClick={() => onQuickNav?.('overview')}
          className="hover:text-[#2a14b4] transition-colors"
        >
          Balaghat Block-7
        </button>
        <span className="text-[#c7c4d7]">•</span>
        <button
          onClick={() => onQuickNav?.('exploration')}
          className="hover:text-[#2a14b4] transition-colors"
        >
          Central Manganese Belt
        </button>
        <span className="text-[#c7c4d7]">•</span>
        <button
          onClick={() => onQuickNav?.('production')}
          className="font-mono hover:text-[#2a14b4] transition-colors"
        >
          Q1 2026 / Week 11
        </button>
      </div>
    </footer>
  );
};
