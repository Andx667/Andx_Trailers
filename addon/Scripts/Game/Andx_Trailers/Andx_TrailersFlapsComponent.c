[ComponentEditorProps(category: "Andx/Trailers", description: "Body with flaps: closes them when the trailer drives off, hides what is inside while all are closed")]
class Andx_TrailersFlapsComponentClass : ScriptComponentClass
{
}

//! The flaps are signals, opened and closed by Andx_TrailersSignalAction.
//! What stands inside is a part without colliders in the slot "Inside" and only has a model while a flap is open.
class Andx_TrailersFlapsComponent : ScriptComponent
{
	[Attribute("", UIWidgets.Auto, desc: "Animation signals of the flaps")]
	protected ref array<string> m_aFlaps;

	[Attribute("2", desc: "Seconds until a flap is closed")]
	protected float m_fFlapTime;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "What is only seen with a flap open", params: "xob")]
	protected ResourceName m_sInside;

	protected static const string SLOT_INSIDE = "Inside";
	protected static const float MAX_SPEED = 1; // m/s, faster: the flaps close
	protected static const int CHECK = 250; // ms

	protected float m_fClosedFor; // seconds since the last flap began to close
	protected bool m_bInsideShown;

	//------------------------------------------------------------------------------------------------
	protected bool IsAnyFlapOpen(IEntity owner)
	{
		foreach (string flap : m_aFlaps)
		{
			if (Andx_CoreSignalsComponent.IsOn(owner, flap))
				return true;
		}

		return false;
	}

	//------------------------------------------------------------------------------------------------
	protected void ShowInside(IEntity owner, bool show)
	{
		SlotManagerComponent slots = SlotManagerComponent.Cast(owner.FindComponent(SlotManagerComponent));
		if (!slots)
			return;

		EntitySlotInfo slot = slots.GetSlotByName(SLOT_INSIDE);
		if (!slot || !slot.GetAttachedEntity())
			return;

		Resource resource;
		if (show)
			resource = Resource.Load(m_sInside);

		if (resource && resource.IsValid())
			slot.GetAttachedEntity().SetObject(resource.GetResource().ToVObject(), string.Empty);
		else
			slot.GetAttachedEntity().SetObject(null, string.Empty);

		m_bInsideShown = show;
	}

	//------------------------------------------------------------------------------------------------
	//! By timer: the engine does not call EOnFrame on clients for vehicles they do not simulate
	protected void Check(IEntity owner)
	{
		if (!owner)
			return;

		bool open = IsAnyFlapOpen(owner);
		if (open)
			m_fClosedFor = 0;
		else
			m_fClosedFor += CHECK * 0.001;

		bool show = m_fClosedFor < m_fFlapTime && !Andx_CoreVehicle.IsWreck(owner);
		if (show != m_bInsideShown && !m_sInside.IsEmpty() && !System.IsConsoleApp())
			ShowInside(owner, show);

		if (!open || !Replication.IsServer())
			return;

		Physics physics = owner.GetPhysics();
		if (!physics || physics.GetVelocity().Length() < MAX_SPEED)
			return;

		foreach (string flap : m_aFlaps)
			Andx_CoreSignalsComponent.Set(owner, flap, 0);
	}

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		if (!GetGame().InPlayMode())
			return;

		m_fClosedFor = m_fFlapTime;
		GetGame().GetCallqueue().CallLater(Check, CHECK, true, owner);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Check);

		super.OnDelete(owner);
	}
}
