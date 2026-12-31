enum Andx_ETrailersSymbol
{
	None,
	Frame,
	Medical,
	MedicalCentre,
	Transport,
	Supply,
	Signals,
	Engineers,
	Infantry,
	MechInfantry,
	Armour,
	Recon,
	Artillery,
	Headquarters,
	Maintenance,
	FDGOUltras
}

[ComponentEditorProps(category: "Andx/Trailers", description: "Number plate and tactical sign, editable per vehicle in the World Editor")]
class Andx_TrailersMarkingsComponentClass : Andx_CoreMarkingsComponentClass
{
}

//! Number plate and tactical sign from Andx Core, with the symbols of the Trailers and the emblem.
//! It sits on the trailer and also serves the attached parts with an Andx_TrailersPartComponent, such as the gate with its sign.
class Andx_TrailersMarkingsComponent : Andx_CoreMarkingsComponent
{
	[Attribute(defvalue: "3", uiwidget: UIWidgets.ComboBox, desc: "Symbol in the frame", enumType: Andx_ETrailersSymbol, category: "Tactical sign")]
	protected Andx_ETrailersSymbol m_eSymbol;

	[Attribute(defvalue: "", uiwidget: UIWidgets.ResourceNamePicker, desc: "Paint of the chassis, empty: camouflage", params: "emat", category: "Paint")]
	protected ResourceName m_sChassisPaint;

	protected static const string CHASSIS_PAINT = "Paint_T15";

	//------------------------------------------------------------------------------------------------
	//! The prefab cannot do this: setting plate and signs would reset it
	override protected string GetMore(notnull array<string> slots)
	{
		if (m_sChassisPaint.IsEmpty())
			return string.Empty;

		return RemapTo(slots, CHASSIS_PAINT, m_sChassisPaint);
	}

	//------------------------------------------------------------------------------------------------
	override protected string GetSymbol()
	{
		return typename.EnumToString(Andx_ETrailersSymbol, m_eSymbol);
	}

	//------------------------------------------------------------------------------------------------
	override protected ResourceName GetMaterial(string key)
	{
		return Andx_TrailersSignTable.Get(key);
	}

	//------------------------------------------------------------------------------------------------
	//! A part that was attached or restored asks its trailer for its markings
	static void Mark(notnull IEntity part)
	{
		Andx_TrailersMarkingsComponent markings = Andx_TrailersMarkingsComponent.Cast(part.GetRootParent().FindComponent(Andx_TrailersMarkingsComponent));
		if (markings)
			markings.Apply(part);
	}

	//------------------------------------------------------------------------------------------------
	//! The trailer and everything attached to it that carries markings
	override protected void ApplyAll(notnull IEntity owner)
	{
		Apply(owner);
		for (IEntity child = owner.GetChildren(); child; child = child.GetSibling())
		{
			if (child.FindComponent(Andx_TrailersPartComponent))
				Apply(child);
		}
	}
}
