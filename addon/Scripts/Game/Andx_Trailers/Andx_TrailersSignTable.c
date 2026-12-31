// Written by tools/build_addon.py
//! Material of every emblem, character and symbol on the plates and signs
class Andx_TrailersSignTable
{
	protected static ref map<string, ResourceName> s_mMaterials;

	//------------------------------------------------------------------------------------------------
	static ResourceName Get(string key)
	{
		if (!s_mMaterials)
			Fill();

		ResourceName material;
		s_mMaterials.Find(key, material);
		return material;
	}

	//------------------------------------------------------------------------------------------------
	protected static void Fill()
	{
		s_mMaterials = new map<string, ResourceName>();
		s_mMaterials.Insert("Echelon_Battalion", "{ECC1A7D9663E2411}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Echelon_Battalion.emat");
		s_mMaterials.Insert("Echelon_Battalion_Dark", "{40522F9738286923}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Echelon_Battalion_Dark.emat");
		s_mMaterials.Insert("Echelon_Company", "{D7AC91DABABC4A74}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Echelon_Company.emat");
		s_mMaterials.Insert("Echelon_Company_Dark", "{9608BA55CF7EEC32}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Echelon_Company_Dark.emat");
		s_mMaterials.Insert("Echelon_None", "{C681A06BCD750F0A}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Echelon_None.emat");
		s_mMaterials.Insert("Echelon_Platoon", "{ECDCD7992B1B3A46}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Echelon_Platoon.emat");
		s_mMaterials.Insert("Echelon_Platoon_Dark", "{9456412EE39A8AE9}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Echelon_Platoon_Dark.emat");
		s_mMaterials.Insert("Echelon_Regiment", "{3ECBC090F6CBEE3A}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Echelon_Regiment.emat");
		s_mMaterials.Insert("Echelon_Regiment_Dark", "{E3D5BEEB6C790BA2}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Echelon_Regiment_Dark.emat");
		s_mMaterials.Insert("Echelon_Section", "{C61568F14B908F6F}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Echelon_Section.emat");
		s_mMaterials.Insert("Echelon_Section_Dark", "{954A2C302AACE6BE}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Echelon_Section_Dark.emat");
		s_mMaterials.Insert("Echelon_Squad", "{71201C9F88C538A2}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Echelon_Squad.emat");
		s_mMaterials.Insert("Echelon_Squad_Dark", "{2095E170D21185BB}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Echelon_Squad_Dark.emat");
		s_mMaterials.Insert("Plate_0_Dark", "{A927F0E312359817}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Plate_0_Dark.emat");
		s_mMaterials.Insert("Plate_1_Dark", "{A8E04457C51C14A3}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Plate_1_Dark.emat");
		s_mMaterials.Insert("Plate_2_Dark", "{71F7E85FA5A4BAC6}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Plate_2_Dark.emat");
		s_mMaterials.Insert("Plate_3_Dark", "{F0B5C2A90B7A423A}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Plate_3_Dark.emat");
		s_mMaterials.Insert("Plate_4_Dark", "{62ED3F82149D7A57}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Plate_4_Dark.emat");
		s_mMaterials.Insert("Plate_5_Dark", "{CF2FC3F00213EDDE}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Plate_5_Dark.emat");
		s_mMaterials.Insert("Plate_6_Dark", "{F7CDCFF841A8935E}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Plate_6_Dark.emat");
		s_mMaterials.Insert("Plate_7_Dark", "{FF6A680FBCAA91FB}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Plate_7_Dark.emat");
		s_mMaterials.Insert("Plate_8_Dark", "{13E6A8D2E6E8FDFE}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Plate_8_Dark.emat");
		s_mMaterials.Insert("Plate_9_Dark", "{7E124C3AF1286914}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Plate_9_Dark.emat");
		s_mMaterials.Insert("Sign_0", "{3B350B50109569E7}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_0.emat");
		s_mMaterials.Insert("Sign_0_Dark", "{4D4C01EF5FC3CFB2}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_0_Dark.emat");
		s_mMaterials.Insert("Sign_1", "{D4A02700B8C9FDEF}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_1.emat");
		s_mMaterials.Insert("Sign_1_Dark", "{BE0F5F67BBD28FF0}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_1_Dark.emat");
		s_mMaterials.Insert("Sign_2", "{66FE867069DB0329}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_2.emat");
		s_mMaterials.Insert("Sign_2_Dark", "{4E3AF617B2E3D1F5}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_2_Dark.emat");
		s_mMaterials.Insert("Sign_3", "{863E023401B2F4B9}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_3.emat");
		s_mMaterials.Insert("Sign_3_Dark", "{E44E6A3780CE3844}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_3_Dark.emat");
		s_mMaterials.Insert("Sign_4", "{D06826CF1D535CA1}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_4.emat");
		s_mMaterials.Insert("Sign_4_Dark", "{0DA0F1CE629CE687}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_4_Dark.emat");
		s_mMaterials.Insert("Sign_5", "{26BE03230052B00B}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_5.emat");
		s_mMaterials.Insert("Sign_5_Dark", "{63DA5EAAD1C98159}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_5_Dark.emat");
		s_mMaterials.Insert("Sign_6", "{37AB68394C887492}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_6.emat");
		s_mMaterials.Insert("Sign_6_Dark", "{573C38D8B82C8F2B}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_6_Dark.emat");
		s_mMaterials.Insert("Sign_7", "{3587F33D6C4DD476}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_7.emat");
		s_mMaterials.Insert("Sign_7_Dark", "{47C9DFE5DB10F1EB}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_7_Dark.emat");
		s_mMaterials.Insert("Sign_8", "{F092C26CD0DA9D04}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_8.emat");
		s_mMaterials.Insert("Sign_8_Dark", "{6818DEE42BD32DDB}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_8_Dark.emat");
		s_mMaterials.Insert("Sign_9", "{CC8B6CDFD3973113}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_9.emat");
		s_mMaterials.Insert("Sign_9_Dark", "{9BEDC07F8FBC0A17}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_9_Dark.emat");
		s_mMaterials.Insert("Sign_A", "{729B26BCC4F2CAEE}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_A.emat");
		s_mMaterials.Insert("Sign_A_Dark", "{11EE16F7562E1BE4}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_A_Dark.emat");
		s_mMaterials.Insert("Sign_B", "{4C12A10D386E33F2}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_B.emat");
		s_mMaterials.Insert("Sign_B_Dark", "{3699ABC15CD2A711}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_B_Dark.emat");
		s_mMaterials.Insert("Sign_Blank", "{CAC7C84798825A4B}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_Blank.emat");
		s_mMaterials.Insert("Sign_C", "{7DBEB50195B71E3A}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_C.emat");
		s_mMaterials.Insert("Sign_C_Dark", "{5BAE08FD803D4550}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_C_Dark.emat");
		s_mMaterials.Insert("Sign_D", "{26B37C60B97DE9A4}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_D.emat");
		s_mMaterials.Insert("Sign_D_Dark", "{F271AEE84610ECD8}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_D_Dark.emat");
		s_mMaterials.Insert("Sign_E", "{329FFBA3EE649978}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_E.emat");
		s_mMaterials.Insert("Sign_E_Dark", "{4D1612EEC080B0A4}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_E_Dark.emat");
		s_mMaterials.Insert("Sign_F", "{389DC0987CD98456}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_F.emat");
		s_mMaterials.Insert("Sign_F_Dark", "{70346AE11DCB59E0}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_F_Dark.emat");
		s_mMaterials.Insert("Sign_G", "{1F9C08BCAB5A0E97}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_G.emat");
		s_mMaterials.Insert("Sign_G_Dark", "{C90AEF334BED9453}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_G_Dark.emat");
		s_mMaterials.Insert("Sign_H", "{03B56BA4CA4C2E53}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_H.emat");
		s_mMaterials.Insert("Sign_H_Dark", "{E9F4F1BEE4948241}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_H_Dark.emat");
		s_mMaterials.Insert("Sign_I", "{FA47324664EF0C46}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_I.emat");
		s_mMaterials.Insert("Sign_I_Dark", "{4550C0EC3727D139}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_I_Dark.emat");
		s_mMaterials.Insert("Sign_J", "{24C6983B0DE8FA9C}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_J.emat");
		s_mMaterials.Insert("Sign_J_Dark", "{06BF83D9BC9DC889}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_J_Dark.emat");
		s_mMaterials.Insert("Sign_K", "{DC6DA47673E0CF7C}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_K.emat");
		s_mMaterials.Insert("Sign_K_Dark", "{2425A23C0E63DA1C}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_K_Dark.emat");
		s_mMaterials.Insert("Sign_L", "{49A72694A9A9BB81}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_L.emat");
		s_mMaterials.Insert("Sign_L_Dark", "{BD24420601062634}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_L_Dark.emat");
		s_mMaterials.Insert("Sign_M", "{B2040047ABE09A89}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_M.emat");
		s_mMaterials.Insert("Sign_M_Dark", "{0B069296E3D053A3}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_M_Dark.emat");
		s_mMaterials.Insert("Sign_N", "{0FA1253D7C723BF8}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_N.emat");
		s_mMaterials.Insert("Sign_N_Dark", "{398AEFE2D9296456}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_N_Dark.emat");
		s_mMaterials.Insert("Sign_O", "{D66F2A9605A16997}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_O.emat");
		s_mMaterials.Insert("Sign_O_Dark", "{E052072027557659}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_O_Dark.emat");
		s_mMaterials.Insert("Sign_P", "{77DB0E40BCBFEDBD}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_P.emat");
		s_mMaterials.Insert("Sign_P_Dark", "{8A5AA0EC705B1208}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_P_Dark.emat");
		s_mMaterials.Insert("Sign_Q", "{C9CDBFA9DBD4932B}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_Q.emat");
		s_mMaterials.Insert("Sign_Q_Dark", "{B8662220CA5F976D}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_Q_Dark.emat");
		s_mMaterials.Insert("Sign_R", "{87B25CABC3E37E6E}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_R.emat");
		s_mMaterials.Insert("Sign_R_Dark", "{07087F1DF1360F10}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_R_Dark.emat");
		s_mMaterials.Insert("Sign_S", "{E4851BCB0B1BCC96}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_S.emat");
		s_mMaterials.Insert("Sign_S_Dark", "{EB2895D79CB369B9}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_S_Dark.emat");
		s_mMaterials.Insert("Sign_T", "{380747AF0018601C}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_T.emat");
		s_mMaterials.Insert("Sign_T_Dark", "{8A3E849A35083EF2}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_T_Dark.emat");
		s_mMaterials.Insert("Sign_U", "{1CF78C01577D32C5}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_U.emat");
		s_mMaterials.Insert("Sign_U_Dark", "{39089BF6A4EE518C}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_U_Dark.emat");
		s_mMaterials.Insert("Sign_V", "{4DFF79BB63CB581B}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_V.emat");
		s_mMaterials.Insert("Sign_V_Dark", "{CDAA1D6528AFE5FF}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_V_Dark.emat");
		s_mMaterials.Insert("Sign_W", "{E151354F522AE19F}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_W.emat");
		s_mMaterials.Insert("Sign_W_Dark", "{1E40D1D046E91B5C}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_W_Dark.emat");
		s_mMaterials.Insert("Sign_X", "{D00C38F151151176}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_X.emat");
		s_mMaterials.Insert("Sign_X_Dark", "{D85FCDD24AA5C1D1}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_X_Dark.emat");
		s_mMaterials.Insert("Sign_Y", "{A6FFED823F572332}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_Y.emat");
		s_mMaterials.Insert("Sign_Y_Dark", "{F976F195CEC14994}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_Y_Dark.emat");
		s_mMaterials.Insert("Sign_Z", "{0F05D36159C6D2AC}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_Z.emat");
		s_mMaterials.Insert("Sign_Z_Dark", "{9EF5C30EFC1116BE}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_Z_Dark.emat");
		s_mMaterials.Insert("Symbol_Armour", "{8FBF7EB54D05E6F1}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_Armour.emat");
		s_mMaterials.Insert("Symbol_Armour_Dark", "{15E8009CE3B161E2}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_Armour_Dark.emat");
		s_mMaterials.Insert("Symbol_Artillery", "{968993185AF1C38D}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_Artillery.emat");
		s_mMaterials.Insert("Symbol_Artillery_Dark", "{A65E12CFF0A1F136}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_Artillery_Dark.emat");
		s_mMaterials.Insert("Symbol_Engineers", "{3D24532AC8EB5708}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_Engineers.emat");
		s_mMaterials.Insert("Symbol_Engineers_Dark", "{FA0E0DB10F725CCA}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_Engineers_Dark.emat");
		s_mMaterials.Insert("Symbol_FDGOUltras", "{1269D1751D322184}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_FDGOUltras.emat");
		s_mMaterials.Insert("Symbol_FDGOUltras_Dark", "{CA9AA08955BC50F2}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_FDGOUltras_Dark.emat");
		s_mMaterials.Insert("Symbol_Frame", "{2C97D6283AC0F324}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_Frame.emat");
		s_mMaterials.Insert("Symbol_Frame_Dark", "{A076D60F6074BFD0}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_Frame_Dark.emat");
		s_mMaterials.Insert("Symbol_Headquarters", "{2686DBF0925669CB}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_Headquarters.emat");
		s_mMaterials.Insert("Symbol_Headquarters_Dark", "{09E30C67260AF519}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_Headquarters_Dark.emat");
		s_mMaterials.Insert("Symbol_Infantry", "{EFDB48274BEFDA91}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_Infantry.emat");
		s_mMaterials.Insert("Symbol_Infantry_Dark", "{29FF2B16BA7F580D}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_Infantry_Dark.emat");
		s_mMaterials.Insert("Symbol_Maintenance", "{F28E65F3EAE2384B}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_Maintenance.emat");
		s_mMaterials.Insert("Symbol_Maintenance_Dark", "{44D6D526050E4473}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_Maintenance_Dark.emat");
		s_mMaterials.Insert("Symbol_MechInfantry", "{0C1F327F3F197EF5}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_MechInfantry.emat");
		s_mMaterials.Insert("Symbol_MechInfantry_Dark", "{C83F0AFC829B05BE}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_MechInfantry_Dark.emat");
		s_mMaterials.Insert("Symbol_Medical", "{2E8BA12D466ED8FA}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_Medical.emat");
		s_mMaterials.Insert("Symbol_Medical_Dark", "{38ABDCAF10BCC2BD}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_Medical_Dark.emat");
		s_mMaterials.Insert("Symbol_MedicalCentre", "{F58DD57AB0474F78}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_MedicalCentre.emat");
		s_mMaterials.Insert("Symbol_MedicalCentre_Dark", "{455007828613C08A}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_MedicalCentre_Dark.emat");
		s_mMaterials.Insert("Symbol_None", "{853859D4ECB28721}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_None.emat");
		s_mMaterials.Insert("Symbol_Recon", "{F73F804B432B5F21}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_Recon.emat");
		s_mMaterials.Insert("Symbol_Recon_Dark", "{B3B78BED1C1B6B9E}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_Recon_Dark.emat");
		s_mMaterials.Insert("Symbol_Signals", "{D141BB42272462A2}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_Signals.emat");
		s_mMaterials.Insert("Symbol_Signals_Dark", "{DF69D1B7346BAA03}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_Signals_Dark.emat");
		s_mMaterials.Insert("Symbol_Supply", "{22C3B2D73E3D0D60}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_Supply.emat");
		s_mMaterials.Insert("Symbol_Supply_Dark", "{8328C58D1950F6DF}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_Supply_Dark.emat");
		s_mMaterials.Insert("Symbol_Transport", "{B7D0FDBED909FECB}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_Transport.emat");
		s_mMaterials.Insert("Symbol_Transport_Dark", "{BDDA8159C0D5DEBF}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Symbol_Transport_Dark.emat");
		s_mMaterials.Insert("Plate_0", "{A927F0E312359817}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Plate_0_Dark.emat");
		s_mMaterials.Insert("Plate_1", "{A8E04457C51C14A3}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Plate_1_Dark.emat");
		s_mMaterials.Insert("Plate_2", "{71F7E85FA5A4BAC6}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Plate_2_Dark.emat");
		s_mMaterials.Insert("Plate_3", "{F0B5C2A90B7A423A}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Plate_3_Dark.emat");
		s_mMaterials.Insert("Plate_4", "{62ED3F82149D7A57}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Plate_4_Dark.emat");
		s_mMaterials.Insert("Plate_5", "{CF2FC3F00213EDDE}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Plate_5_Dark.emat");
		s_mMaterials.Insert("Plate_6", "{F7CDCFF841A8935E}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Plate_6_Dark.emat");
		s_mMaterials.Insert("Plate_7", "{FF6A680FBCAA91FB}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Plate_7_Dark.emat");
		s_mMaterials.Insert("Plate_8", "{13E6A8D2E6E8FDFE}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Plate_8_Dark.emat");
		s_mMaterials.Insert("Plate_9", "{7E124C3AF1286914}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Plate_9_Dark.emat");
		s_mMaterials.Insert("Plate_Blank", "{CAC7C84798825A4B}Assets/Vehicles/Wheeled/Trailers/Data/Signs/Sign_Blank.emat");
	}
}
