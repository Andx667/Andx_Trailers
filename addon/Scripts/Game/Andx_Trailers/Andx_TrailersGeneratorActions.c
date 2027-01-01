//! Starts and stops the generator at its instruments
class Andx_TrailersGeneratorAction : ScriptedUserAction
{
	[Attribute("", UIWidgets.EditBox, "Signal that has to be on for the action to be offered")]
	protected string m_sOnlyWith;

	protected Andx_TrailersGeneratorComponent m_Generator;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Generator = Andx_TrailersGeneratorComponent.Get(pOwnerEntity);
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		if (!m_Generator || Andx_CoreVehicle.IsWreck(GetOwner()))
			return false;

		return m_sOnlyWith.IsEmpty() || Andx_CoreSignalsComponent.IsOn(GetOwner(), m_sOnlyWith);
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		if (m_Generator.IsRunning() || m_Generator.HasFuel())
			return true;

		SetCannotPerformReason("Tank empty");
		return false;
	}

	//------------------------------------------------------------------------------------------------
	//! The server decides
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (RplSession.Mode() != RplMode.Client && m_Generator)
			m_Generator.SetRunning(!m_Generator.IsRunning());
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (!m_Generator)
			return false;

		if (m_Generator.IsRunning())
			outName = "Stop generator";
		else
			outName = "Start generator";

		outName += string.Format(" (%1 / %2 l)", Math.Round(m_Generator.GetFuel()), Math.Round(m_Generator.GetMaxFuel()));
		return true;
	}
}

//! Refuelling of the game at a filler neck behind a flap
class Andx_TrailersRefuelAction : SCR_RefuelAtSupportStationAction
{
	[Attribute("", UIWidgets.EditBox, "Signal that has to be on for the action to be offered")]
	protected string m_sOnlyWith;

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		if (!m_sOnlyWith.IsEmpty() && !Andx_CoreSignalsComponent.IsOn(GetOwner(), m_sOnlyWith))
			return false;

		return super.CanBeShownScript(user);
	}
}
