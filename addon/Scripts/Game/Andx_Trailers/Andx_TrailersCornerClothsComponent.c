[ComponentEditorProps(category: "Andx/Trailers", description: "Roof with four walls: the cloth of the corners while one side stays shut")]
class Andx_TrailersCornerClothsComponentClass : ScriptComponentClass
{
}

[BaseContainerProps()]
class Andx_TrailersCornerCloth
{
	[Attribute("", UIWidgets.EditBox, "Animation signal of the side wall")]
	string m_sSide;

	[Attribute("", UIWidgets.EditBox, "Slot on the end wall")]
	string m_sSlot;

	[Attribute("", UIWidgets.ResourceNamePicker, "Model of the cloth", "xob")]
	ResourceName m_sModel;

	bool m_bShown;
	float m_fSideShutFor; // seconds since the side wall began to close
}

//! With both walls of a corner up, its cloth is a part of the side wall. With the side shut, another one hangs between end wall and side wall.
//! That one turns with the end wall and only has a model while it is needed. Every computer with a picture decides for itself, by the signals.
class Andx_TrailersCornerClothsComponent : ScriptComponent
{
	[Attribute("", UIWidgets.Object, "One for each corner")]
	protected ref array<ref Andx_TrailersCornerCloth> m_aCloths;

	[Attribute("", UIWidgets.EditBox, "Animation signal of the end walls")]
	protected string m_sEnds;

	[Attribute("3.2", UIWidgets.EditBox, "Seconds until a wall is shut")]
	protected float m_fWallTime;

	protected static const int CHECK = 250; // ms

	protected float m_fEndsShutFor; // seconds since the end walls began to close

	//------------------------------------------------------------------------------------------------
	protected void Show(IEntity owner, notnull Andx_TrailersCornerCloth cloth, bool show)
	{
		SlotManagerComponent slots = SlotManagerComponent.Cast(owner.FindComponent(SlotManagerComponent));
		if (!slots)
			return;

		EntitySlotInfo slot = slots.GetSlotByName(cloth.m_sSlot);
		if (!slot || !slot.GetAttachedEntity())
			return;

		Resource resource;
		if (show)
			resource = Resource.Load(cloth.m_sModel);

		if (resource && resource.IsValid())
			slot.GetAttachedEntity().SetObject(resource.GetResource().ToVObject(), string.Empty);
		else
			slot.GetAttachedEntity().SetObject(null, string.Empty);

		cloth.m_bShown = show;
	}

	//------------------------------------------------------------------------------------------------
	//! \return seconds for which the wall has been shut, 0 while it is open
	protected float ShutFor(IEntity owner, string signalName, float before)
	{
		if (Andx_CoreSignalsComponent.IsOn(owner, signalName))
			return 0;

		return before + CHECK * 0.001;
	}

	//------------------------------------------------------------------------------------------------
	//! By timer: the engine does not call EOnFrame on clients for vehicles they do not simulate
	protected void Check(IEntity owner)
	{
		if (!owner)
			return;

		m_fEndsShutFor = ShutFor(owner, m_sEnds, m_fEndsShutFor);
		bool endsUp = m_fEndsShutFor < m_fWallTime && !Andx_CoreVehicle.IsWreck(owner);
		foreach (Andx_TrailersCornerCloth cloth : m_aCloths)
		{
			cloth.m_fSideShutFor = ShutFor(owner, cloth.m_sSide, cloth.m_fSideShutFor);
			bool show = endsUp && cloth.m_fSideShutFor >= m_fWallTime;
			if (show != cloth.m_bShown)
				Show(owner, cloth, show);
		}
	}

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		if (!GetGame().InPlayMode() || System.IsConsoleApp())
			return;

		m_fEndsShutFor = m_fWallTime;
		foreach (Andx_TrailersCornerCloth cloth : m_aCloths)
			cloth.m_fSideShutFor = m_fWallTime;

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
