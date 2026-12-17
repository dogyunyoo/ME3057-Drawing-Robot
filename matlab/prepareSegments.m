% prepareSegments.m
% Extract the line traces from the digit image ONCE and save them.
% Every trial then loads the same DigitSegments.mat, so the input
% never changes between trials (only the radius does).
%
% Uses imageToPixelSegments() from the Arduino Engineering Kit
% Drawing Robot curriculum (Section 4.6) - it must be on the MATLAB path.

imgFile = 'digits_0to9.png';
img = imread(imgFile);

[segmentsPix, xLimPix, yLimPix] = imageToPixelSegments(img);

% Preview: segmentsPix rows are [row col], so plot col (x) vs row (y)
figure; hold on; axis ij equal;
for ii = 1:numel(segmentsPix)
    seg = segmentsPix{ii};
    plot(seg(:, 2), seg(:, 1), 'LineWidth', 1.5);
end
title(sprintf('%d extracted segments - check every digit looks right', ...
      numel(segmentsPix)));

save('DigitSegments.mat', 'segmentsPix', 'xLimPix', 'yLimPix', 'imgFile');
fprintf('Saved DigitSegments.mat (%d segments)\n', numel(segmentsPix));
