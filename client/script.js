let ShipSelected = null
let ShipSize = 0
let initshipx = 0
let initshipy = 0

// call when server reset the ship the player has selected to place on the grid
client.on("clearselectedShip",()=>{
    ShipSelected = null
})

// when player select a ship type 
function OnselectShip(shipobject){
    ShipSelected = shipobject.id
    ShipSize = shipobject.width
    //just for testing purpose
    alert(shipID + " was clicked"); 

}

// when player click on the grid
function OnGridClick(e){

    // if the player has ship type selected, it put it on the grid where his cursor is
    if (ShipSelected){

        initshipx = e.offsetX
        initshipy = e.offsetY

    }


}
function OnGridRelease(e){

    // if the player has ship type selected, it put it on the grid where his cursor is
    if (ShipSelected){

        client.emit("send_TryPutShipOnGrid",{
        initx : initshipx,
        inity : initshipy,
        endx : e.offsetX,
        endy : e.offsetY,
        size : ShipSize
        })
    }
}
//listen to ships type buttons, to check when player select a ship type
document.getElementById("shipsbuttons").addEventListener("click", function(e) {
    if(e.target) {
        OnselectShip(e.target);
    }

 });

 
 // move a preview of the ship type the player has selected when mouse move
 document.addEventListener("mousemove", function(e) {
     if (!ShipSelected) return
     
     let x = e.clientX;
     let y = e.clientY;
     
     
     document.getElementById(ShipSelected).style.left = x + "px";
     document.getElementById(ShipSelected).style.top = y + "px";
    });
    
grid.onmousedown = OnGridClick
grid.onmouseup = OnGridRelease