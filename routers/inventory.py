from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from database import get_db
from models import InventoryItem

router = APIRouter()
templates = Jinja2Templates(directory="templates")


@router.get("/inventory", response_class=HTMLResponse)
def inventory_list(request: Request, db: Session = Depends(get_db)):
    items = db.query(InventoryItem).order_by(InventoryItem.id.desc()).all()
    return templates.TemplateResponse(request, "inventory.html", {
        "items": items,
        "mode": "create",
        "item": None,
    })


@router.post("/inventory")
def create_item(
    request: Request,
    nama_barang: str = Form(...),
    kategori: str = Form(""),
    stok: int = Form(...),
    harga: int = Form(...),
    deskripsi: str = Form(""),
    db: Session = Depends(get_db),
):
    new_item = InventoryItem(
        nama_barang=nama_barang,
        kategori=kategori,
        stok=stok,
        harga=harga,
        deskripsi=deskripsi,
    )
    db.add(new_item)
    db.commit()

    return RedirectResponse(url="/inventory?success=1", status_code=303)


@router.get("/inventory/{item_id}/edit", response_class=HTMLResponse)
def edit_page(item_id: int, request: Request, db: Session = Depends(get_db)):
    item = db.query(InventoryItem).filter(InventoryItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Barang tidak ditemukan")

    items = db.query(InventoryItem).order_by(InventoryItem.id.desc()).all()
    return templates.TemplateResponse(request, "inventory.html", {
        "items": items,
        "mode": "edit",
        "item": item,
    })


@router.post("/inventory/{item_id}/edit")
def update_item(
    item_id: int,
    request: Request,
    nama_barang: str = Form(...),
    kategori: str = Form(""),
    stok: int = Form(...),
    harga: int = Form(...),
    deskripsi: str = Form(""),
    db: Session = Depends(get_db),
):
    item = db.query(InventoryItem).filter(InventoryItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Barang tidak ditemukan")

    item.nama_barang = nama_barang
    item.kategori = kategori
    item.stok = stok
    item.harga = harga
    item.deskripsi = deskripsi
    db.commit()

    return RedirectResponse(url=f"/inventory?updated=1", status_code=303)


@router.post("/inventory/{item_id}/delete")
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(InventoryItem).filter(InventoryItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Barang tidak ditemukan")

    db.delete(item)
    db.commit()

    return RedirectResponse(url="/inventory?deleted=1", status_code=303)
