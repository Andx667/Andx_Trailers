[ComponentEditorProps(category: "Andx/Trailers", description: "Red and yellow warning boards at the rear, off by default")]
class Andx_TrailersWarningBoardsComponentClass : ScriptComponentClass
{
}

//! The boards with their arms are a part in the slot "Warning", without replication and without collider: hidden, it is an entity without a model.
//! They fold down together with the tailgate, whether they are there or not.
class Andx_TrailersWarningBoardsComponent : ScriptComponent
{
	[Attribute(defvalue: "0", uiwidget: UIWidgets.CheckBox, desc: "Red and yellow warning boards at the rear"), RplProp(onRplName: "Apply")]
	protected bool m_bFitted;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Boards with their arms", params: "xob", category: "Models")]
	protected ResourceName m_sModel;

	protected static const string SLOT = "Warning";
	protected static const int RETRY = 200;
	protected static const int MAX_RETRIES = 50;

	protected int m_iRetries;

	//------------------------------------------------------------------------------------------------
	bool IsFitted()
	{
		return m_bFitted;
	}

	//------------------------------------------------------------------------------------------------
	//! Server
	void SetFitted(bool fitted)
	{
		if (!Replication.IsServer() || fitted == m_bFitted)
			return;

		m_bFitted = fitted;
		Replication.BumpMe();
		Apply();
	}

	//------------------------------------------------------------------------------------------------
	//! On every computer that shows a picture
	protected void Apply()
	{
		if (System.IsConsoleApp() || !GetGame())
			return;

		GetGame().GetCallqueue().Remove(Apply);
		SlotManagerComponent slots = SlotManagerComponent.Cast(GetOwner().FindComponent(SlotManagerComponent));
		if (!slots)
			return;

		EntitySlotInfo slot = slots.GetSlotByName(SLOT);
		if (!slot)
			return;

		IEntity boards = slot.GetAttachedEntity();
		if (!boards) // the slots are filled a little later than the vehicle
		{
			if (GetGame().InPlayMode() && m_iRetries++ < MAX_RETRIES)
				GetGame().GetCallqueue().CallLater(Apply, RETRY);

			return;
		}

		Resource resource;
		if (m_bFitted)
			resource = Resource.Load(m_sModel);

		if (resource && resource.IsValid())
			boards.SetObject(resource.GetResource().ToVObject(), string.Empty);
		else
			boards.SetObject(null, string.Empty);
	}

	//------------------------------------------------------------------------------------------------
	//! For players who join later
	override bool RplSave(ScriptBitWriter writer)
	{
		writer.WriteBool(m_bFitted);
		return true;
	}

	//------------------------------------------------------------------------------------------------
	override bool RplLoad(ScriptBitReader reader)
	{
		if (!reader.ReadBool(m_bFitted))
			return false;

		Apply();
		return true;
	}

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		SetEventMask(owner, EntityEvent.INIT);
	}

	//------------------------------------------------------------------------------------------------
	override void EOnInit(IEntity owner)
	{
		Apply();
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Apply);

		super.OnDelete(owner);
	}

#ifdef WORKBENCH
	//------------------------------------------------------------------------------------------------
	override bool _WB_OnKeyChanged(IEntity owner, BaseContainer src, string key, BaseContainerList ownerContainers, IEntity parent)
	{
		Apply();
		return false;
	}
#endif
}
