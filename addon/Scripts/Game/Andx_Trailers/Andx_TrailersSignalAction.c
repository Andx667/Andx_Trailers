//! Opens or closes parts that move together, such as gate and warning boards, by switching their animation signals between 0 and 1
class Andx_TrailersSignalAction : ScriptedUserAction
{
	[Attribute("", UIWidgets.Auto, "Signals of the animations. The first one tells whether the parts are open")]
	protected ref array<string> m_aSignals;

	[Attribute("", UIWidgets.Auto, "Signals of other parts that also need all but the first signal: while one of them is open, closing leaves those as they are")]
	protected ref array<string> m_aOthers;

	[Attribute("Open", UIWidgets.EditBox, "Text while the parts are closed")]
	protected string m_sTextOn;

	[Attribute("Close", UIWidgets.EditBox, "Text while the parts are open")]
	protected string m_sTextOff;

	protected SignalsManagerComponent m_Signals;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Signals = SignalsManagerComponent.Cast(pOwnerEntity.FindComponent(SignalsManagerComponent));
	}

	//------------------------------------------------------------------------------------------------
	protected bool IsOpen()
	{
		return m_Signals && !m_aSignals.IsEmpty() && m_Signals.GetSignalValue(m_Signals.AddOrFindSignal(m_aSignals[0])) > 0.5;
	}

	//------------------------------------------------------------------------------------------------
	protected bool IsAnyOtherOpen(IEntity owner)
	{
		foreach (string signalName : m_aOthers)
		{
			if (Andx_CoreSignalsComponent.IsOn(owner.GetRootParent(), signalName))
				return true;
		}

		return false;
	}

	//------------------------------------------------------------------------------------------------
	//! Nothing moves on a wreck
	override bool CanBeShownScript(IEntity user)
	{
		return !Andx_CoreVehicle.IsWreck(GetOwner());
	}

	//------------------------------------------------------------------------------------------------
	//! The server decides, Andx_CoreSignalsComponent shows it to all players
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (RplSession.Mode() == RplMode.Client)
			return;

		bool open = !IsOpen();
		bool shared = !open && IsAnyOtherOpen(pOwnerEntity);
		foreach (int i, string signalName : m_aSignals)
		{
			if (i == 0 || !shared)
				Andx_CoreSignalsComponent.Set(pOwnerEntity.GetRootParent(), signalName, open);
		}
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (IsOpen())
			outName = m_sTextOff;
		else
			outName = m_sTextOn;

		return true;
	}
}
