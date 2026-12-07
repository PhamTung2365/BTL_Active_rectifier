%% TINH TOAN MACH LOC LCL VA THIET KE LAI VONG DONG (theo tai lieu "Filter Design For Single Phase Inverter", PELAB)
%  Chay: matlab -batch "cd design; lcl_design"
%  Cac buoc (tai lieu thay): 0) gia tri co ban; 1) Li theo dap mach dong; 2) Cf = x.Cb;
%  3) Lg = r.Li theo do suy giam ig(h_sw)/i(h_sw); 4) f_res, kiem tra 10 f_n < f_res < f_sw/2; 5) Rd = 1/(3 w_res Cf)
%  Dieu khien: thiet ke PR theo mo hinh loc L (L = Li + Lg), f_c << f_res; kiem tra lai voi doi tuong LCL day du + tre.
P = 2000; E = 220; fn = 50; wn = 2*pi*fn; Vdc = 400; fs = 20e3; Ts = 1/fs; Td = 1.5*Ts;
I_pk = sqrt(2)*P/E;                                  % 12,86 A

% Buoc 0: gia tri co ban
Zb = E^2/P; Cb = 1/(wn*Zb); Lb = Zb/wn;
fprintf('Buoc 0: Zb = %.2f Ohm, Cb = %.2f uF, Lb = %.2f mH\n', Zb, Cb*1e6, Lb*1e3);

% Buoc 1: Li theo dap mach dong. Dieu che DON CUC: song hai dong cat o 2 f_s, dIpp,max = Vdc/(8 Li f_s)
ripple = 0.20;                                       % 20 % dong dinh
Li_calc = Vdc/(8*fs*ripple*I_pk);
Li = 1.0e-3;                                         % lam tron
fprintf('Buoc 1: Li = Vdc/(8 fs %%ripple I) = %.3f mH -> chon Li = %.2f mH (dIpp = %.2f A = %.1f %%)\n', ...
        Li_calc*1e3, Li*1e3, Vdc/(8*fs*Li), 100*Vdc/(8*fs*Li)/I_pk);

% Buoc 2: Cf = x Cb
x = 0.025;  Cf_calc = x*Cb;  Cf = 3.3e-6;
fprintf('Buoc 2: Cf = %.1f%% Cb = %.2f uF -> chon Cf = %.1f uF (Q = %.0f var = %.1f %% P)\n', ...
        100*x, Cf_calc*1e6, Cf*1e6, E^2*wn*Cf, 100*E^2*wn*Cf/P);

% Buoc 3: Lg = r Li theo do suy giam tai tan so song hai dong cat h_sw = 2 f_s (don cuc)
w_sw = 2*pi*2*fs;
a = Li*Cb*w_sw^2;
for att = [0.20 0.05 0.02 0.01]
    r = (1/att + 1)/(a*x - 1);  Lg_ = r*Li;
    fr = sqrt((Li + Lg_)/(Li*Lg_*Cf))/(2*pi);
    fprintf('   %%i = %4.1f %% -> r = %.4f, Lg = %.3f mH, f_res = %.0f Hz\n', 100*att, r, Lg_*1e3, fr);
end
att = 0.01;
r = (1/att + 1)/(a*x - 1);  Lg_calc = r*Li;  Lg = 0.5e-3;
fprintf('Buoc 3: a = Li Cb w_sw^2 = %.0f; chon %%i = %.0f %% -> r = %.3f, Lg = %.3f mH -> chon Lg = %.2f mH\n', ...
        a, 100*att, r, Lg_calc*1e3, Lg*1e3);
att_real = 1/abs(1 + (Lg/Li)*(1 - a*Cf/Cb));
fprintf('        voi gia tri chon: ig(2fs)/i(2fs) = %.2f %%\n', 100*att_real);

% Kiem tra dieu kien 2 va buoc 4
fprintf('Dieu kien 2: Li + Lg = %.2f mH < 0,1 Lb = %.2f mH\n', (Li + Lg)*1e3, 0.1*Lb*1e3);
w_res = sqrt((Li + Lg)/(Li*Lg*Cf));  f_res = w_res/(2*pi);
fprintf('Buoc 4: f_res = %.0f Hz; 10 f_n = %.0f < f_res < f_s/2 = %.0f Hz; f_s/6 = %.0f Hz (TI: f_res > f_s/6)\n', ...
        f_res, 10*fn, fs/2, fs/6);

% Buoc 5: Rd
Rd_calc = 1/(3*w_res*Cf);  Rd = 3.3;
fprintf('Buoc 5: Rd = 1/(3 w_res Cf) = %.2f Ohm -> chon Rd = %.1f Ohm\n', Rd_calc, Rd);

% ---------------- Vong dong: PR theo mo hinh loc L (L = Li + Lg) ----------------
rLi = 0.06; rLg = 0.04;                              % dien tro cuon cam (tong 0,1 Ohm nhu ban cu)
L = Li + Lg;  rL = rLi + rLg;
s = tf('s');
% doi tuong LCL tu u_conv -> i_g (dong phia luoi, chieu tu luoi vao bo bien doi), e_n = 0
Zc = Rd + 1/(Cf*s);
G_lcl = minreal(Zc/((Li*s + rLi)*(Lg*s + rLg) + Zc*((Li*s + rLi) + (Lg*s + rLg))));
G_L = 1/(L*s + rL);
fprintf('\nVong dong: mo hinh L = %.2f mH, rL = %.2f Ohm\n', L*1e3, rL);
for fc = [1000 750 500]
    wc = 2*pi*fc; PM = 60;
    Gc = exp(-1j*wc*Td)/(1j*wc*L + rL);
    Ac = PM - (angle(Gc)*180/pi + 180);
    Kp = cosd(Ac)/abs(Gc);  Kr = tand(-Ac)*Kp*(wc^2 - wn^2)/wc;
    Gpr = (Kp*s^2 + (2*pi*Kp + Kr)*s + Kp*wn^2)/(s^2 + 2*pi*s + wn^2);   % wrc = pi
    % kiem tra roi rac chinh xac: PR Tustin, tre tinh toan z^-1, ZOH cua PWM
    Gprz = c2d(Gpr, Ts, 'tustin');
    z = tf('z', Ts);
    Lz_lcl = Gprz*z^-1*c2d(G_lcl, Ts, 'zoh');
    Lz_L   = Gprz*z^-1*c2d(G_L, Ts, 'zoh');
    [gm1, pm1, ~, wc1] = margin(Lz_L);
    [gm2, pm2, wg2, wc2] = margin(Lz_lcl);
    p = pole(feedback(Lz_lcl, 1));
    fprintf(['fc = %4d Hz: Kpr = %.3f, Kir = %.1f | loc L: fc = %.0f Hz, PM = %.1f, GM = %.1f dB | ' ...
             'LCL: fc = %.0f Hz, PM = %.1f, GM = %.1f dB (f = %.0f Hz), max|p| = %.4f\n'], ...
            fc, Kp, Kr/(2*pi), wc1/2/pi, pm1, 20*log10(gm1), wc2/2/pi, pm2, 20*log10(gm2), wg2/2/pi, max(abs(p)));
    % khong co dien tro damping
    Zc0 = 1/(Cf*s);
    G0 = minreal(Zc0/((Li*s + rLi)*(Lg*s + rLg) + Zc0*((Li*s + rLi) + (Lg*s + rLg))));
    p0 = pole(feedback(Gprz*z^-1*c2d(G0, Ts, 'zoh'), 1));
    fprintf('            khong Rd: max|p| = %.4f (%s)\n', max(abs(p0)), string(max(abs(p0)) < 1));
end
