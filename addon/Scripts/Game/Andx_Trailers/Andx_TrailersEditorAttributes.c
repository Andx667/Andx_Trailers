//! Finds what an entry of the Game Master stands for
class Andx_TrailersEditor
{
	//------------------------------------------------------------------------------------------------
	//! \return the component of a trailer, null for everything else and for wrecks
	static GenericComponent Find(Managed item, typename type)
	{
		SCR_EditableEntityComponent editable = SCR_EditableEntityComponent.Cast(item);
		if (!editable || !editable.GetOwner() || Andx_CoreVehicle.IsWreck(editable.GetOwner()))
			return null;

		return GenericComponent.Cast(editable.GetOwner().FindComponent(type));
	}
}

//! Game Master, properties of a trailer: red and yellow warning boards at the rear
[BaseContainerProps(), SCR_BaseEditorAttributeCustomTitle()]
class Andx_TrailersWarningBoardsEditorAttribute : SCR_BaseEditorAttribute
{
	//------------------------------------------------------------------------------------------------
	override SCR_BaseEditorAttributeVar ReadVariable(Managed item, SCR_AttributesManagerEditorComponent manager)
	{
		Andx_TrailersWarningBoardsComponent part = Andx_TrailersWarningBoardsComponent.Cast(Andx_TrailersEditor.Find(item, Andx_TrailersWarningBoardsComponent));
		if (!part)
			return null;

		return SCR_BaseEditorAttributeVar.CreateBool(part.IsFitted());
	}

	//------------------------------------------------------------------------------------------------
	override void WriteVariable(Managed item, SCR_BaseEditorAttributeVar var, SCR_AttributesManagerEditorComponent manager, int playerID)
	{
		Andx_TrailersWarningBoardsComponent part = Andx_TrailersWarningBoardsComponent.Cast(Andx_TrailersEditor.Find(item, Andx_TrailersWarningBoardsComponent));
		if (var && part)
			part.SetFitted(var.GetBool());
	}
}

//! Game Master, properties of a trailer: canvas. 0 taken down, 1 up with open rear, 2 closed all round
[BaseContainerProps(), SCR_BaseEditorAttributeCustomTitle()]
class Andx_TrailersCanvasEditorAttribute : SCR_BaseFloatValueHolderEditorAttribute
{
	//------------------------------------------------------------------------------------------------
	override SCR_BaseEditorAttributeVar ReadVariable(Managed item, SCR_AttributesManagerEditorComponent manager)
	{
		Andx_TrailersCanvasComponent part = Andx_TrailersCanvasComponent.Cast(Andx_TrailersEditor.Find(item, Andx_TrailersCanvasComponent));
		if (!part)
			return null;

		return SCR_BaseEditorAttributeVar.CreateInt(part.GetState());
	}

	//------------------------------------------------------------------------------------------------
	override void WriteVariable(Managed item, SCR_BaseEditorAttributeVar var, SCR_AttributesManagerEditorComponent manager, int playerID)
	{
		Andx_TrailersCanvasComponent part = Andx_TrailersCanvasComponent.Cast(Andx_TrailersEditor.Find(item, Andx_TrailersCanvasComponent));
		if (var && part && var.GetInt() != part.GetState())
			part.Set(var.GetInt() > 0, var.GetInt() != 1);
	}
}

//! Game Master, properties of a trailer: olive or camouflaged canvas
[BaseContainerProps(), SCR_BaseEditorAttributeCustomTitle()]
class Andx_TrailersCamouflageEditorAttribute : SCR_BaseEditorAttribute
{
	//------------------------------------------------------------------------------------------------
	override SCR_BaseEditorAttributeVar ReadVariable(Managed item, SCR_AttributesManagerEditorComponent manager)
	{
		Andx_TrailersCanvasComponent part = Andx_TrailersCanvasComponent.Cast(Andx_TrailersEditor.Find(item, Andx_TrailersCanvasComponent));
		if (!part)
			return null;

		return SCR_BaseEditorAttributeVar.CreateBool(part.IsCamouflaged());
	}

	//------------------------------------------------------------------------------------------------
	override void WriteVariable(Managed item, SCR_BaseEditorAttributeVar var, SCR_AttributesManagerEditorComponent manager, int playerID)
	{
		Andx_TrailersCanvasComponent part = Andx_TrailersCanvasComponent.Cast(Andx_TrailersEditor.Find(item, Andx_TrailersCanvasComponent));
		if (var && part)
			part.SetCamouflaged(var.GetBool());
	}
}
