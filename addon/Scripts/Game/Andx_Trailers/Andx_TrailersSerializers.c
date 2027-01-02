//! Saved games: warning boards
class Andx_TrailersWarningBoardsComponentSerializer : ScriptedComponentSerializer
{
	//------------------------------------------------------------------------------------------------
	override static typename GetTargetType()
	{
		return Andx_TrailersWarningBoardsComponent;
	}

	//------------------------------------------------------------------------------------------------
	override protected ESerializeResult Serialize(notnull IEntity owner, notnull GenericComponent component, notnull SaveContext context)
	{
		Andx_TrailersWarningBoardsComponent part = Andx_TrailersWarningBoardsComponent.Cast(component);
		bool fitted = part.IsFitted();
		context.WriteValue("version", 1);
		context.WriteValue("fitted", fitted);
		return ESerializeResult.OK;
	}

	//------------------------------------------------------------------------------------------------
	//! Reads in the order in which it was written, otherwise nothing is found
	override protected bool Deserialize(notnull IEntity owner, notnull GenericComponent component, notnull LoadContext context)
	{
		Andx_TrailersWarningBoardsComponent part = Andx_TrailersWarningBoardsComponent.Cast(component);
		int version;
		context.ReadValue("version", version);
		bool fitted;
		if (context.ReadValue("fitted", fitted))
		{
			part.SetFitted(fitted);
		}

		return true;
	}
}

//! Saved games: canvas. Boards and tailgate are not saved, they start closed
class Andx_TrailersCanvasComponentSerializer : ScriptedComponentSerializer
{
	//------------------------------------------------------------------------------------------------
	override static typename GetTargetType()
	{
		return Andx_TrailersCanvasComponent;
	}

	//------------------------------------------------------------------------------------------------
	override protected ESerializeResult Serialize(notnull IEntity owner, notnull GenericComponent component, notnull SaveContext context)
	{
		Andx_TrailersCanvasComponent part = Andx_TrailersCanvasComponent.Cast(component);
		bool fitted = part.IsFitted();
		bool flapClosed = part.IsFlapClosed();
		bool camouflage = part.IsCamouflaged();
		context.WriteValue("version", 1);
		context.WriteValue("fitted", fitted);
		context.WriteValue("flapClosed", flapClosed);
		context.WriteValue("camouflage", camouflage);
		return ESerializeResult.OK;
	}

	//------------------------------------------------------------------------------------------------
	//! Reads in the order in which it was written, otherwise nothing is found
	override protected bool Deserialize(notnull IEntity owner, notnull GenericComponent component, notnull LoadContext context)
	{
		Andx_TrailersCanvasComponent part = Andx_TrailersCanvasComponent.Cast(component);
		int version;
		context.ReadValue("version", version);
		bool fitted;
		bool flapClosed;
		bool camouflage;
		if (context.ReadValue("fitted", fitted) && context.ReadValue("flapClosed", flapClosed) && context.ReadValue("camouflage", camouflage))
		{
			part.SetCamouflaged(camouflage);
			part.Set(fitted, flapClosed);
		}

		return true;
	}
}

//! Saved games: whether the generator runs. The game saves the fuel itself
class Andx_TrailersGeneratorComponentSerializer : ScriptedComponentSerializer
{
	//------------------------------------------------------------------------------------------------
	override static typename GetTargetType()
	{
		return Andx_TrailersGeneratorComponent;
	}

	//------------------------------------------------------------------------------------------------
	override protected ESerializeResult Serialize(notnull IEntity owner, notnull GenericComponent component, notnull SaveContext context)
	{
		bool running = Andx_TrailersGeneratorComponent.Cast(component).IsRunning();
		context.WriteValue("version", 1);
		context.WriteValue("running", running);
		return ESerializeResult.OK;
	}

	//------------------------------------------------------------------------------------------------
	//! Reads in the order in which it was written, otherwise nothing is found
	override protected bool Deserialize(notnull IEntity owner, notnull GenericComponent component, notnull LoadContext context)
	{
		int version;
		context.ReadValue("version", version);
		bool running;
		if (context.ReadValue("running", running))
			Andx_TrailersGeneratorComponent.Cast(component).Restore(running);

		return true;
	}
}
