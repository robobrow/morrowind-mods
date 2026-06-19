$R->set({f=>'script_text'}, <<'SCRIPT');
begin Anu_Red_Ghostfence

short doOnce

if ( doOnce == 0 )
    if ( "Anu_R_Seal"->GetDisabled == 1 )
        disable
        set doOnce to 1
    endif
endif

End
SCRIPT
