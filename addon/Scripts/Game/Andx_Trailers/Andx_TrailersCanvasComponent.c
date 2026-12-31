[ComponentEditorProps(category: "Andx/Trailers", description: "Canvas of the 1.5 t trailer: put up and taken down, rear flap rolled up or down, olive or camouflaged cloth")]
class Andx_TrailersCanvasComponentClass : ScriptComponentClass
{
}

//! Roof with sides and front, and the rear flap, hang in slots of their own. They are entities without replication and without colliders,
//! so every computer sets them up from the values here. A part that is not there is an entity without a model.
//! The cloth is tied to boards and tailgate: the side boards open only while it is down, the tailgate while the flap is rolled up.
class Andx_TrailersCanvasComponent : ScriptComponent
{
	[Attribute(defvalue: "0", uiwidget: UIWidgets.CheckBox, desc: "Canvas is up at the start"), RplProp(onRplName: "Apply")]
	protected bool m_bFitted;

	[Attribute(defvalue: "1", uiwidget: UIWidgets.CheckBox, desc: "Rear flap closed at the start"), RplProp(onRplName: "Apply")]
	protected bool m_bFlapClosed;

	[Attribute(defvalue: "1", uiwidget: UIWidgets.CheckBox, desc: "Camouflaged cloth instead of plain olive"), RplProp(onRplName: "Apply")]
	protected bool m_bCamouflage;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Material of the camouflaged cloth", params: "emat", category: "Models")]
	protected ResourceName m_sCamouflage;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Roof, sides and front", params: "xob", category: "Models")]
	protected ResourceName m_sRoof;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Rear flap hanging down", params: "xob", category: "Models")]
	protected ResourceName m_sFlapDown;

	[Attribute("", UIWidgets.ResourceNamePicker, desc: "Rear flap rolled up", params: "xob", category: "Models")]
	protected ResourceName m_sFlapUp;

	static const string GATE = "Trailers_T15_Gate"; // signals
	static const ref array<string> SIDES = {"Trailers_T15_Board_L", "Trailers_T15_Board_R"};

	protected static const int RETRY = 200;
	protected static const int MAX_RETRIES = 50;

	protected int m_iRetries;

	//------------------------------------------------------------------------------------------------
	static Andx_TrailersCanvasComponent Get(IEntity part)
	{
		if (!part)
			return null;

		return Andx_TrailersCanvasComponent.Cast(part.GetRootParent().FindComponent(Andx_TrailersCanvasComponent));
	}

	//------------------------------------------------------------------------------------------------
	bool IsFitted()
	{
		return m_bFitted;
	}

	//------------------------------------------------------------------------------------------------
	bool IsFlapClosed()
	{
		return m_bFlapClosed;
	}

	//------------------------------------------------------------------------------------------------
	//! \return 0 taken down, 1 up with open rear, 2 closed all round
	int GetState()
	{
		if (!m_bFitted)
			return 0;

		if (m_bFlapClosed)
			return 2;

		return 1;
	}

	//------------------------------------------------------------------------------------------------
	bool IsCamouflaged()
	{
		return m_bCamouflage;
	}

	//------------------------------------------------------------------------------------------------
	bool IsGateOpen()
	{
		return Andx_CoreSignalsComponent.IsOn(GetOwner(), GATE);
	}

	//------------------------------------------------------------------------------------------------
	//! Server: puts the canvas up or takes it down for everybody. The flap stays rolled up above an open tailgate
	void SetFitted(bool fitted)
	{
		Set(fitted, m_bFlapClosed && !(fitted && IsGateOpen()));
	}

	//------------------------------------------------------------------------------------------------
	//! Server: everything at once. What is tied to the cloth closes
	void Set(bool fitted, bool flapClosed)
	{
		if (!Replication.IsServer() || (fitted == m_bFitted && flapClosed == m_bFlapClosed))
			return;

		m_bFitted = fitted;
		m_bFlapClosed = flapClosed;
		if (fitted)
		{
			foreach (string side : SIDES)
			{
				if (Andx_CoreSignalsComponent.IsOn(GetOwner(), side))
					Andx_CoreSignalsComponent.Set(GetOwner(), side, 0);
			}

			if (flapClosed && IsGateOpen())
				Andx_CoreSignalsComponent.Set(GetOwner(), GATE, 0);
		}

		Replication.BumpMe();
		Apply();
	}

	//------------------------------------------------------------------------------------------------
	//! Server
	void SetCamouflaged(bool camouflage)
	{
		if (!Replication.IsServer() || camouflage == m_bCamouflage)
			return;

		m_bCamouflage = camouflage;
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

		IEntity roof = GetPart(slots, "Canvas");
		IEntity flap = GetPart(slots, "Canvas_Flap");
		if (!roof || !flap) // the slots are filled a little later than the vehicle
		{
			if (GetGame().InPlayMode() && m_iRetries++ < MAX_RETRIES)
				GetGame().GetCallqueue().CallLater(Apply, RETRY);

			return;
		}

		if (!m_bFitted)
		{
			roof.SetObject(null, string.Empty);
			flap.SetObject(null, string.Empty);
			return;
		}

		string remap;
		if (m_bCamouflage)
			remap = string.Format("$remap 'Canvas' '%1';", m_sCamouflage);

		Show(roof, m_sRoof, remap);
		if (m_bFlapClosed)
			Show(flap, m_sFlapDown, remap);
		else
			Show(flap, m_sFlapUp, remap);
	}

	//------------------------------------------------------------------------------------------------
	protected static IEntity GetPart(notnull SlotManagerComponent slots, string name)
	{
		EntitySlotInfo slot = slots.GetSlotByName(name);
		if (!slot)
			return null;

		return slot.GetAttachedEntity();
	}

	//------------------------------------------------------------------------------------------------
	protected static void Show(IEntity part, ResourceName model, string remap = "")
	{
		Resource resource = Resource.Load(model);
		if (part && resource && resource.IsValid())
			part.SetObject(resource.GetResource().ToVObject(), remap);
	}

	//------------------------------------------------------------------------------------------------
	//! For players who join later
	override bool RplSave(ScriptBitWriter writer)
	{
		writer.WriteBool(m_bFitted);
		writer.WriteBool(m_bFlapClosed);
		writer.WriteBool(m_bCamouflage);
		return true;
	}

	//------------------------------------------------------------------------------------------------
	override bool RplLoad(ScriptBitReader reader)
	{
		if (!reader.ReadBool(m_bFitted) || !reader.ReadBool(m_bFlapClosed) || !reader.ReadBool(m_bCamouflage))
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

//! At the rear, from outside: puts the canvas up or takes it down
class Andx_TrailersCanvasFitAction : ScriptedUserAction
{
	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(user);
		return character && !character.IsInVehicle() && Andx_TrailersCanvasComponent.Get(GetOwner()) && !Andx_CoreVehicle.IsWreck(GetOwner());
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		if (Andx_CoreVehicle.IsStanding(GetOwner().GetRootParent()))
			return true;

		SetCannotPerformReason("The trailer must stand still");
		return false;
	}

	//------------------------------------------------------------------------------------------------
	//! Checks again: the trailer may have moved off meanwhile
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!Replication.IsServer() || !CanBeShownScript(pUserEntity) || !CanBePerformedScript(pUserEntity))
			return;

		Andx_TrailersCanvasComponent canvas = Andx_TrailersCanvasComponent.Get(pOwnerEntity);
		canvas.SetFitted(!canvas.IsFitted());
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		Andx_TrailersCanvasComponent canvas = Andx_TrailersCanvasComponent.Get(GetOwner());
		outName = "Put up canvas";
		if (canvas && canvas.IsFitted())
			outName = "Take down canvas";

		return true;
	}
}

//! At the rear: rolls the flap up or lets it down
class Andx_TrailersCanvasFlapAction : ScriptedUserAction
{
	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		Andx_TrailersCanvasComponent canvas = Andx_TrailersCanvasComponent.Get(GetOwner());
		return canvas && canvas.IsFitted() && ChimeraCharacter.Cast(user) && !Andx_CoreVehicle.IsWreck(GetOwner());
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		Andx_TrailersCanvasComponent canvas = Andx_TrailersCanvasComponent.Get(GetOwner());
		if (canvas.IsFlapClosed() || !canvas.IsGateOpen())
			return true;

		SetCannotPerformReason("Close the tailgate first");
		return false;
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!Replication.IsServer() || !CanBeShownScript(pUserEntity) || !CanBePerformedScript(pUserEntity))
			return;

		Andx_TrailersCanvasComponent canvas = Andx_TrailersCanvasComponent.Get(pOwnerEntity);
		canvas.Set(true, !canvas.IsFlapClosed());
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		Andx_TrailersCanvasComponent canvas = Andx_TrailersCanvasComponent.Get(GetOwner());
		outName = "Close canvas flap";
		if (canvas && canvas.IsFlapClosed())
			outName = "Roll up canvas flap";

		return true;
	}
}

//! Side board or tailgate below the canvas: the cloth is tied to it
class Andx_TrailersBoardAction : Andx_TrailersSignalAction
{
	[Attribute("0", UIWidgets.CheckBox, "Tailgate, tied to the rear flap only")]
	protected bool m_bGate;

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		Andx_TrailersCanvasComponent canvas = Andx_TrailersCanvasComponent.Get(GetOwner());
		if (IsOpen() || !canvas || !canvas.IsFitted() || (m_bGate && !canvas.IsFlapClosed()))
			return true;

		if (m_bGate)
			SetCannotPerformReason("Roll up the flap first");
		else
			SetCannotPerformReason("Take down the canvas first");

		return false;
	}

	//------------------------------------------------------------------------------------------------
	//! Checks again: the cloth may have come down meanwhile
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (CanBePerformedScript(pUserEntity))
			super.PerformAction(pOwnerEntity, pUserEntity);
	}
}
