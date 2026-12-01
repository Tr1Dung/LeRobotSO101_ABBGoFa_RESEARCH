MODULE EGM_Joint
    ! Joint-mode EGM for keyboard jogging / SO101 teleop (RobotWare 7, OmniCore / GoFa)
    ! Prereqs on the controller:
    !   - Option 3124-1 Externally Guided Motion
    !   - Communication > Transmission Protocol: Name "UCdevice", Type UDPUC,
    !     Remote Address = IP of the PC running Python (127.0.0.1 if RobotStudio is on the same PC),
    !     Remote Port = 6510
    !   - Motion > External Motion Interface Data: "default" exists (it does by default)

    VAR egmident egmID1;
    VAR egmstate egmSt1;
    ! Convergence box per joint [deg]. Kept small; with a huge CondTime EGM keeps running anyway.
    CONST egm_minmax egm_j:=[-0.1,0.1];

    PROC main()
        EGMReset egmID1;
        EGMGetId egmID1;
        egmSt1:=EGMGetState(egmID1);
        TPWrite "EGM state: "\Num:=egmSt1;

        IF egmSt1<=EGM_STATE_CONNECTED THEN
            EGMSetupUC ROB_1,egmID1,"default","UCdevice"\Joint;
        ENDIF

        EGMActJoint egmID1
            \J1:=egm_j\J2:=egm_j\J3:=egm_j
            \J4:=egm_j\J5:=egm_j\J6:=egm_j
            \SampleRate:=4
            \MaxSpeedDeviation:=20.0;

        ! Runs until Python stops sending / program is stopped.
        EGMRunJoint egmID1,EGM_STOP_HOLD\J1\J2\J3\J4\J5\J6
            \CondTime:=2000000
            \RampInTime:=0.05;

        egmSt1:=EGMGetState(egmID1);
        IF egmSt1=EGM_STATE_CONNECTED THEN
            TPWrite "Reset EGM instance egmID1";
            EGMReset egmID1;
        ENDIF
    ENDPROC
ENDMODULE
