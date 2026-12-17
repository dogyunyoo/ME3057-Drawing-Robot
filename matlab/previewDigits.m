% previewDigits.m  (no robot needed)
% 1) Shows how big the digits will be on YOUR whiteboard for a given
%    fraction, so you can pick a size before the lab (target ~5 cm tall).
% 2) Shows the reduced path for each radius - useful as a video graphic.
%
% Needs WhiteboardLimits.mat (from curriculum Task 4) and the curriculum
% functions transformPixelsToMeters() and reduceSegment() on the path.

fraction = 1.05;                 % share of drawable area used (curriculum default)
    radii_mm = [2 4 8 16];

load DigitSegments.mat segmentsPix xLimPix yLimPix
load WhiteboardLimits.mat xLim yLim

segM = transformPixelsToMeters(segmentsPix, xLim, yLim, xLimPix, yLimPix, fraction);
allPts = vertcat(segM{:});
fprintf('Drawing size: %.1f cm wide x %.1f cm tall (fraction = %.2f)\n', ...
    100 * (max(allPts(:, 1)) - min(allPts(:, 1))), 100 * (max(allPts(:, 2)) - min(allPts(:, 2))), fraction);
fprintf('Approx. digit height: %.1f cm (2 rows)\n', 100 * (max(allPts(:, 2)) - min(allPts(:, 2))) / 2);

figure('Name', 'Reduced paths by radius');
for k = 1:numel(radii_mm)
    subplot(numel(radii_mm), 1, k); hold on; axis ij equal;
    nPts = 0;
    for ii = 1:numel(segM)
        red = reduceSegment(segM{ii}, radii_mm(k) / 1000);
        nPts = nPts + size(red, 1);
        plot(100 * red(:, 1), 100 * red(:, 2), '.-');
    end
    title(sprintf('radius = %d mm  (%d points)', radii_mm(k), nPts));
    xlabel('x (cm)'); ylabel('y (cm)');
end
