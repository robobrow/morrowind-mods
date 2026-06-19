$R->set({f=>'script_text'}, <<'SCRIPT');
begin Anu_Red_Wizard

short doOnce

if ( doOnce == 0 )
    if ( GetHealth <= 0 )
        "Anu_R_Seal"->Disable
        "Anu_R_Seal_Light"->Disable
        set doOnce to 1
    endif
endif

End
SCRIPT
