%% HE SO DA CHUAN HOA CHO BO DIEU KHIEN SO (dsp_isr.m) - goi tu params_sim.m
%  Quy tac chuan hoa (Digital PE, tr. 45-47): heso = he so vat ly * IN_max / OUT_max
%  Bien trong DSP deu o dang tuong doi (pu) theo I_b, U_b, Udc_b, F_b.
P_dsp = struct();
P_dsp.Ts     = Ts;       P_dsp.TBPRD = TBPRD;
P_dsp.I_b    = I_b;      P_dsp.U_b   = U_b;   P_dsp.Udc_b = Udc_b;  P_dsp.F_b = F_b;
% trinh tu khoi dong
P_dsp.t_en   = t_en;     P_dsp.vref0 = Vref0/Udc_b;  P_dsp.vref1 = Vdc/Udc_b;  P_dsp.t_ramp = t_ramp;
P_dsp.udc_min = 50/Udc_b;
% PI dien ap: vao u_dc (pu Udc_b) -> ra I_m* (pu I_b); Euler lui (tr. 45)
P_dsp.kpv    = Kp_v*Udc_b/I_b;
P_dsp.kiv    = Ki_v*Ts*Udc_b/I_b;
P_dsp.im_max = Im_max/I_b;
% PR dong dien: vao i (pu I_b) -> ra u_L* (pu U_b)
P_dsp.kp     = Kp_i*I_b/U_b;
P_dsp.kr     = Kr_i*I_b/U_b;
P_dsp.w1     = w0;       P_dsp.wrc = wrc;
P_dsp.thd    = sw_thd*1.5*w0*Ts;                       % bu tre tinh toan + PWM (rad)
P_dsp.pr_method = pr_method;
P_dsp.b_pr   = num_PR*I_b/U_b;   P_dsp.a_pr = den_PR;   % Tustin prewarp (tuy chon)
% Notch 100 Hz (Tustin prewarp) tren u_dc
P_dsp.b_n    = num_N;    P_dsp.a_n = den_N;   P_dsp.sw_notch = sw_notch;
% Feedforward e_n
P_dsp.sw_ff  = sw_ff;
% SOGI (Tustin prewarp hoac Euler tien / lui) + PLL (PI Euler lui, NCO tr. 47)
P_dsp.k_sogi = k_sogi;   P_dsp.w0 = w0;
P_dsp.sogi_method = sogi_method;
P_dsp.b_d = num_D;  P_dsp.a_d = den_D;  P_dsp.b_q = num_Q;  P_dsp.a_q = den_Q;   % Tustin prewarp 50 Hz
P_dsp.f0     = f_n/F_b;
P_dsp.kpp    = Kp_pll/(2*pi*F_b);
P_dsp.kip    = Ki_pll*Ts/(2*pi*F_b);
P_dsp.dwmax  = dw_max/(2*pi*F_b);
