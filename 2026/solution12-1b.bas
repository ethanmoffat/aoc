DIM stk(39)
DIM nums(1999)
OPEN "I", #1, "Transfer:input12-1.txt"
C=0
WHILE NOT EOF(1)
    INPUT #1,nums(C)
    C = C+1
WEND
CLOSE #1

PRINT "Read "; C; " Numbers"; CHR$(7)

CALL sort(nums(), C, stk())

PRINT "Sort complete"

REM goto skips printing array, comment for debug
GOTO SkipOutput 
FOR ndx = 0 TO C-1
  PRINT nums(ndx);
  IF ndx > 0 AND ndx MOD 10 = 0 THEN PRINT
NEXT ndx
PRINT

SkipOutput:
DIM vals(2)
DIM cnts(2)
cnts(0)=10000: cnts(1)=10000: cnts(2)=10000
FOR ndx = 0 TO C-1
  cval = nums(ndx)
  cnt = 1
  WHILE ndx+1 < C AND cval = nums(ndx+1)
    cnt = cnt+1
    ndx = ndx + 1
  WEND
  IF cnt < cnts(0) THEN Case1
  IF cnt < cnts(1) THEN Case2
  IF cnt < cnts(2) THEN Case3
  GOTO Done

Case1:
    SWAP cnts(1), cnts(2)
    SWAP vals(1), vals(2)
    SWAP cnts(0), cnts(1)
    SWAP vals(0), vals(1)
    SWAP cnt, cnts(0)
    SWAP cval, vals(0)
    GOTO Done
Case2:
    SWAP cnts(1), cnts(2)
    SWAP vals(1), vals(2)
    SWAP cnt, cnts(1)
    SWAP cval, vals(1)
    GOTO Done
Case3:
    SWAP cnt, cnts(2)
    SWAP cval, vals(2)
    GOTO Done
REM Done: REM for debugging vals/cnts along the way
    FOR i = 0 TO 2
        PRINT vals(i);"/";cnts(i);"; ";
    NEXT i
    PRINT CHR$(7)
Done:
NEXT ndx

EndLoop:
PRINT "vals=";vals(0);",";vals(1);",";vals(2);CHR$(7)
answer=vals(0)*vals(1)*vals(2)
PRINT "answer=";answer;CHR$(7)

END


SUB sort(Arr(), Count, Stack()) STATIC
  Top = 2
  Stack(1) = 0
  Stack(2) = Count - 1
  WHILE Top > 0
    Hi = Stack(Top)
    Lo = Stack(Top - 1)
    Top = Top - 2
    WHILE Lo < Hi
      Pivot = Arr((Lo + Hi) \ 2)
      Up = Lo
      Down = Hi
      WHILE Up <= Down
        WHILE Arr(Up) < Pivot
          Up = Up + 1
        WEND
        WHILE Arr(Down) > Pivot
          Down = Down - 1
        WEND
        IF Up <= Down THEN SWAP Arr(Up), Arr(Down): Up = Up + 1: Down = Down - 1
      WEND
      IF Down - Lo < Hi - Up THEN Top = Top + 2: Stack(Top - 1) = Up: Stack(Top) = Hi: Hi = Down ELSE Top = Top + 2: Stack(Top - 1) = Lo: Stack(Top) = Down: Lo = Up
    WEND
  WEND
END SUB

