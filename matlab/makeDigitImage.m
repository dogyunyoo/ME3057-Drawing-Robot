function makeDigitImage(outFile, fontName)
% makeDigitImage  Render digits 0-9 (black on white) in a 2x5 grid.
%   makeDigitImage()                          -> digits_0to9.png, Arial
%   makeDigitImage('digits.png','Consolas')   -> custom file / font
%
% The image is the FIXED input for every trial. Run once, then run
% prepareSegments.m so all trials use exactly the same extracted paths.
% Also writes digits_layout.csv (digit, row, col) for photo cropping later.

if nargin < 1, outFile = 'digits_0to9.png'; end
if nargin < 2, fontName = 'Arial'; end

W = 1000; H = 400;          % image size in pixels
nCols = 5; nRows = 2;
cellW = W / nCols;
cellH = H / nRows;

fig = figure('Visible', 'off', 'Color', 'w', 'Units', 'pixels', ...
             'Position', [100 100 W H]);
ax = axes(fig, 'Units', 'pixels', 'Position', [0 0 W H]);
axis(ax, [0 W 0 H]);
axis(ax, 'off');
hold(ax, 'on');

layout = zeros(10, 3);      % [digit row col]
for d = 0:9
    r = floor(d / nCols);   % 0 = top row
    c = mod(d, nCols);
    xc = (c + 0.5) * cellW;
    yc = H - (r + 0.5) * cellH;
    text(ax, xc, yc, num2str(d), ...
        'FontName', fontName, 'FontUnits', 'pixels', ...
        'FontSize', 0.70 * cellH, 'Color', 'k', ...
        'HorizontalAlignment', 'center', 'VerticalAlignment', 'middle');
    layout(d + 1, :) = [d r c];
end

img = print(fig, '-RGBImage', '-r0');
close(fig);
imwrite(img, outFile);

T = array2table(layout, 'VariableNames', {'digit', 'row', 'col'});
writetable(T, 'digits_layout.csv');

figure; imshow(img); title(sprintf('Saved %s (%s)', outFile, fontName), 'Interpreter', 'none');
fprintf('Saved %s and digits_layout.csv\n', outFile);
end
