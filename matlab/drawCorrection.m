function xScale = drawCorrection()
% drawCorrection  Measured horizontal scale correction (calibration).
%   Test square (8 cm commanded) came out 9 cm wide, 8 cm tall
%   (2026-12-09, Base 1.02 m). The tape-measure errors in Base/L1/L2 we
%   checked cannot explain this (they would change height too), so it is
%   most likely the robot body tilting as it moves sideways (the
%   curriculum model treats the robot as one point). Horizontal commands
%   are scaled about the drawing center.
%   Run 1: xScale = 1      -> 8.0 cm commanded drew 9.0 cm wide (gain 1.125)
%   Run 2: xScale = 8/9    -> 7.1 cm commanded drew 8.5 cm wide (gain 1.195)
%   Run 3: xScale = 0.84   -> 6.7 cm commanded drew 7.5 cm wide (gain 1.116)
%          (height 8.5 cm in run 3; 8.0 cm in runs 1-2)
%   Width gain over 3 runs: 1.145 mean, ~0.04 SD -> a consistent bias, so it
%   is corrected: xScale = 1/1.145 = 0.873. What is left (about +/-0.3-0.5 cm
%   in width and height between runs) is random, not corrected - it goes in
%   the uncertainty. Do not re-tune after every run (that chases noise).
%   Set to 1 to switch the correction off. Keep it fixed for all trials.
xScale = 0.873;
end
