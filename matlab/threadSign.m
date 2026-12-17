function s = threadSign()
% threadSign  Direction fix for how the thread is wound on each spool.
%   [1 1]   = thread wound as in the curriculum (+ command lets thread out)
%   [-1 -1] = both spools wound the other way (+ command takes thread in)
%   Set once after the spool direction test; used by drawSquareTest and
%   drawDigitsTrial. Keep it the same for every trial.
s = [1 1];
end
