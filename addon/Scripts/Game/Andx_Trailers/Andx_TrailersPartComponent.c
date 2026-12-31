[ComponentEditorProps(category: "Andx/Trailers", description: "Hides an attached part once its vehicle is destroyed, or swaps it for a burnt one, and gives it the markings of its trailer")]
class Andx_TrailersPartComponentClass : Andx_CorePartComponentClass
{
}

//! Part from Andx Core that carries signs of its trailer
class Andx_TrailersPartComponent : Andx_CorePartComponent
{
	//------------------------------------------------------------------------------------------------
	override protected void OnNewModel(IEntity owner)
	{
		Andx_TrailersMarkingsComponent.Mark(owner);
	}
}
