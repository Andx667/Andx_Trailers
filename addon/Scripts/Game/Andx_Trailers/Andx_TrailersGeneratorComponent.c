[ComponentEditorProps(category: "Andx/Trailers", description: "Generator: runs on the fuel of the vehicle's own tank")]
class Andx_TrailersGeneratorComponentClass : ScriptComponentClass
{
}

void Andx_TrailersGeneratorInvoker(Andx_TrailersGeneratorComponent generator, bool running);
typedef func Andx_TrailersGeneratorInvoker;

//! The server holds the state and burns the fuel, every computer plays the sound.
//! It makes no power by itself: other mods can listen to GetOnRunningChanged() and call SetRunning().
class Andx_TrailersGeneratorComponent : ScriptComponent
{
	[Attribute("9.8", UIWidgets.EditBox, desc: "Fuel use in litres per hour", params: "0 1000 0.1")]
	protected float m_fFuelUse;

	[Attribute("0", UIWidgets.CheckBox, desc: "Runs from the start of the scenario")]
	protected bool m_bRunsAtStart;

	[Attribute("SOUND_GENERATOR_LP", UIWidgets.EditBox, desc: "Event in the sound component of the vehicle, played while it runs")]
	protected string m_sSound;

	[RplProp(onRplName: "OnRunningReplicated")]
	protected bool m_bRunning;

	protected static const int CHECK = 1000; // ms
	protected static const float RESERVE = 0.05; // litres that stay in the tank
	protected static const int BURN_EVERY = 5; // checks, so that the fuel is not sent every second

	protected int m_iChecks;
	protected AudioHandle m_Sound = AudioHandle.Invalid;
	protected FuelManagerComponent m_Fuel;
	protected ref ScriptInvokerBase<Andx_TrailersGeneratorInvoker> m_OnRunningChanged;

	//------------------------------------------------------------------------------------------------
	//! Called on every computer
	ScriptInvokerBase<Andx_TrailersGeneratorInvoker> GetOnRunningChanged()
	{
		if (!m_OnRunningChanged)
			m_OnRunningChanged = new ScriptInvokerBase<Andx_TrailersGeneratorInvoker>();

		return m_OnRunningChanged;
	}

	//------------------------------------------------------------------------------------------------
	static Andx_TrailersGeneratorComponent Get(IEntity vehicle)
	{
		if (!vehicle)
			return null;

		return Andx_TrailersGeneratorComponent.Cast(vehicle.FindComponent(Andx_TrailersGeneratorComponent));
	}

	//------------------------------------------------------------------------------------------------
	bool IsRunning()
	{
		return m_bRunning;
	}

	//------------------------------------------------------------------------------------------------
	//! Litres in the tank
	float GetFuel()
	{
		if (!m_Fuel)
			return 0;

		return m_Fuel.GetTotalFuel();
	}

	//------------------------------------------------------------------------------------------------
	bool HasFuel()
	{
		return GetFuel() > RESERVE;
	}

	//------------------------------------------------------------------------------------------------
	float GetMaxFuel()
	{
		if (!m_Fuel)
			return 0;

		return m_Fuel.GetTotalMaxFuel();
	}

	//------------------------------------------------------------------------------------------------
	//! Litres per hour
	float GetFuelUse()
	{
		return m_fFuelUse;
	}

	//------------------------------------------------------------------------------------------------
	//! Server only
	void SetFuel(float litres)
	{
		if (!m_Fuel || !Replication.IsServer())
			return;

		array<BaseFuelNode> nodes = {};
		m_Fuel.GetFuelNodesList(nodes);
		foreach (BaseFuelNode node : nodes)
		{
			float part = Math.Clamp(litres, 0, node.GetMaxFuel());
			node.SetFuel(part);
			litres -= part;
		}
	}

	//------------------------------------------------------------------------------------------------
	//! Server only
	//! \return false if it cannot be started
	bool SetRunning(bool running)
	{
		if (!Replication.IsServer())
			return false;

		if (running && (!HasFuel() || Andx_CoreVehicle.IsWreck(GetOwner())))
			return false;

		if (running == m_bRunning)
			return true;

		m_bRunning = running;
		m_iChecks = 0;
		Replication.BumpMe();
		OnRunningReplicated();
		return true;
	}

	//------------------------------------------------------------------------------------------------
	protected void OnRunningReplicated()
	{
		UpdateSound();
		if (m_OnRunningChanged)
			m_OnRunningChanged.Invoke(this, m_bRunning);
	}

	//------------------------------------------------------------------------------------------------
	protected void UpdateSound()
	{
		if (System.IsConsoleApp() || m_bRunning == (m_Sound != AudioHandle.Invalid))
			return;

		SoundComponent sound = SoundComponent.Cast(GetOwner().FindComponent(SoundComponent));
		if (!sound)
			return;

		if (m_bRunning)
		{
			m_Sound = sound.SoundEvent(m_sSound);
		}
		else
		{
			sound.Terminate(m_Sound);
			m_Sound = AudioHandle.Invalid;
		}
	}

	//------------------------------------------------------------------------------------------------
	//! On this computer
	bool IsSoundPlaying()
	{
		return m_Sound != AudioHandle.Invalid && !AudioSystem.IsSoundPlayed(m_Sound);
	}

	//------------------------------------------------------------------------------------------------
	//! Also starts the sound for players who have just joined or come near
	protected void Check()
	{
		UpdateSound();
		if (!m_bRunning || !Replication.IsServer())
			return;

		if (Andx_CoreVehicle.IsWreck(GetOwner()))
		{
			SetRunning(false);
			return;
		}

		m_iChecks++;
		if (m_iChecks < BURN_EVERY)
			return;

		m_iChecks = 0;
		SetFuel(GetFuel() - m_fFuelUse * BURN_EVERY * CHECK / 3600000.0);
		if (!HasFuel())
			SetRunning(false);
	}

	//------------------------------------------------------------------------------------------------
	protected void Start()
	{
		SetRunning(true);
	}

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		if (!GetGame().InPlayMode())
			return;

		m_Fuel = FuelManagerComponent.Cast(owner.FindComponent(FuelManagerComponent));
		GetGame().GetCallqueue().CallLater(Check, CHECK, true);
		if (m_bRunsAtStart && Replication.IsServer())
			GetGame().GetCallqueue().CallLater(Start, 0, false);
	}

	//------------------------------------------------------------------------------------------------
	//! Saved games: the saved state counts, not the one set in the World Editor
	void Restore(bool running)
	{
		GetGame().GetCallqueue().Remove(Start);
		SetRunning(running);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
		{
			GetGame().GetCallqueue().Remove(Check);
			GetGame().GetCallqueue().Remove(Start);
		}

		if (m_Sound != AudioHandle.Invalid)
		{
			SoundComponent sound = SoundComponent.Cast(owner.FindComponent(SoundComponent));
			if (sound)
				sound.Terminate(m_Sound);
		}

		super.OnDelete(owner);
	}
}
