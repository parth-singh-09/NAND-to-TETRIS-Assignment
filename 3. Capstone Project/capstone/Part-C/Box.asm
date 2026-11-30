
// Nand2Tetris Capstone Project
// Roll Number: 2501730144
// K = 44
// Box: 16 pixels wide, 20 pixels high, starting at row 24

(START)
    // Check whether a key is pressed
    @KBD
    D=M
    @DRAW
    D;JNE

    // No key pressed: set white
    @color
    M=0
    @UPDATE
    0;JMP

(DRAW)
    // Key pressed: set black
    @color
    M=-1

(UPDATE)
    // Starting screen address = 16384 + (44 * 32) = 17792
    @17792
    D=A
    @screenAddr
    M=D

    // Height = 20 rows
    @20
    D=A
    @rows
    M=D

(LOOP)
    // Draw or clear one 16-pixel word
    @color
    D=M
    @screenAddr
    A=M
    M=D

    // Move to next screen row
    @32
    D=A
    @screenAddr
    M=D+M

    // Decrease row counter
    @rows
    MD=M-1
    @LOOP
    D;JGT

    // Repeat continuously
    @START
    0;JMP
