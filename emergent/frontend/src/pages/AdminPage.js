import { useState, useEffect } from "react";
import axios from "axios";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Card } from "@/components/ui/card";
import { Trash2, Edit, Plus, Save, X } from "lucide-react";
import { toast } from "sonner";
import { ImportanceTag } from "@/components/AffairCard";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export default function AdminPage() {
  const [affairs, setAffairs] = useState([]);
  const [categories, setCategories] = useState([]);
  const [regions, setRegions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [editingId, setEditingId] = useState(null);
  const [showAddForm, setShowAddForm] = useState(false);

  const [formData, setFormData] = useState({
    title: "",
    short_description: "",
    date: "",
    month: "",
    year: "2025",
    region_id: "",
    category_id: "",
    importance: "Medium",
    source: "",
  });

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [affairsRes, categoriesRes, regionsRes] = await Promise.all([
        axios.get(`${API}/current-affairs?limit=200`),
        axios.get(`${API}/categories`),
        axios.get(`${API}/regions`),
      ]);

      setAffairs(affairsRes.data);
      setCategories(categoriesRes.data);
      setRegions(regionsRes.data);
    } catch (error) {
      console.error("Error fetching data:", error);
      toast.error("Failed to load data");
    } finally {
      setLoading(false);
    }
  };

  const handleInputChange = (field, value) => {
    setFormData({ ...formData, [field]: value });
    
    // Auto-populate month from date
    if (field === "date" && value) {
      const date = new Date(value);
      const month = date.getMonth() + 1;
      const year = date.getFullYear();
      setFormData(prev => ({ ...prev, month: month.toString(), year: year.toString() }));
    }
  };

  const resetForm = () => {
    setFormData({
      title: "",
      short_description: "",
      date: "",
      month: "",
      year: "2025",
      region_id: "",
      category_id: "",
      importance: "Medium",
      source: "",
    });
    setEditingId(null);
    setShowAddForm(false);
  };

  const handleAdd = async () => {
    try {
      const payload = {
        ...formData,
        month: parseInt(formData.month),
        year: parseInt(formData.year),
      };
      await axios.post(`${API}/current-affairs`, payload);
      toast.success("Current affair added successfully");
      resetForm();
      fetchData();
    } catch (error) {
      console.error("Error adding affair:", error);
      toast.error(error.response?.data?.detail || "Failed to add current affair");
    }
  };

  const handleEdit = (affair) => {
    setFormData({
      title: affair.title,
      short_description: affair.short_description,
      date: affair.date,
      month: affair.month.toString(),
      year: affair.year.toString(),
      region_id: affair.region_id,
      category_id: affair.category_id,
      importance: affair.importance,
      source: affair.source || "",
    });
    setEditingId(affair.id);
    setShowAddForm(false);
  };

  const handleUpdate = async () => {
    try {
      const payload = {
        ...formData,
        month: parseInt(formData.month),
        year: parseInt(formData.year),
      };
      await axios.put(`${API}/current-affairs/${editingId}`, payload);
      toast.success("Current affair updated successfully");
      resetForm();
      fetchData();
    } catch (error) {
      console.error("Error updating affair:", error);
      toast.error("Failed to update current affair");
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm("Are you sure you want to delete this current affair?")) return;

    try {
      await axios.delete(`${API}/current-affairs/${id}`);
      toast.success("Current affair deleted successfully");
      fetchData();
    } catch (error) {
      console.error("Error deleting affair:", error);
      toast.error("Failed to delete current affair");
    }
  };

  const isFormValid = () => {
    return (
      formData.title &&
      formData.short_description &&
      formData.date &&
      formData.month &&
      formData.year &&
      formData.region_id &&
      formData.category_id &&
      formData.importance
    );
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="text-center">
          <div className="inline-block h-12 w-12 animate-spin rounded-full border-4 border-solid border-accent border-r-transparent mb-4"></div>
          <p className="text-lg text-muted-foreground">Loading...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="py-8 px-6">
      <div className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="text-4xl md:text-5xl font-bold tracking-tight leading-tight mb-3" data-testid="admin-title">
            Admin Dashboard
          </h1>
          <p className="text-lg leading-relaxed text-slate-600 dark:text-slate-300">
            Manage current affairs content
          </p>
        </div>
        <Button
          onClick={() => {
            resetForm();
            setShowAddForm(!showAddForm);
          }}
          className="h-10 px-6 rounded-full"
          data-testid="add-new-button"
        >
          {showAddForm ? (
            <><X className="h-4 w-4 mr-2" /> Cancel</>
          ) : (
            <><Plus className="h-4 w-4 mr-2" /> Add New</>
          )}
        </Button>
      </div>

      {/* Add/Edit Form */}
      {(showAddForm || editingId) && (
        <Card className="p-6 mb-8" data-testid="admin-form">
          <h2 className="text-xl font-semibold mb-4">
            {editingId ? "Edit Current Affair" : "Add New Current Affair"}
          </h2>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
            <div className="md:col-span-2">
              <label className="text-sm font-medium mb-2 block">Title *</label>
              <Input
                value={formData.title}
                onChange={(e) => handleInputChange("title", e.target.value)}
                placeholder="Enter title"
                data-testid="input-title"
              />
            </div>

            <div className="md:col-span-2">
              <label className="text-sm font-medium mb-2 block">Description *</label>
              <Textarea
                value={formData.short_description}
                onChange={(e) => handleInputChange("short_description", e.target.value)}
                placeholder="Enter exam-oriented description"
                rows={4}
                data-testid="input-description"
              />
            </div>

            <div>
              <label className="text-sm font-medium mb-2 block">Date *</label>
              <Input
                type="date"
                value={formData.date}
                onChange={(e) => handleInputChange("date", e.target.value)}
                data-testid="input-date"
              />
            </div>

            <div>
              <label className="text-sm font-medium mb-2 block">Source</label>
              <Input
                value={formData.source}
                onChange={(e) => handleInputChange("source", e.target.value)}
                placeholder="e.g., PIB, State Government"
                data-testid="input-source"
              />
            </div>

            <div>
              <label className="text-sm font-medium mb-2 block">Region *</label>
              <Select value={formData.region_id} onValueChange={(val) => handleInputChange("region_id", val)}>
                <SelectTrigger data-testid="select-region">
                  <SelectValue placeholder="Select region" />
                </SelectTrigger>
                <SelectContent>
                  {regions.map((region) => (
                    <SelectItem key={region.id} value={region.id}>
                      {region.name} ({region.type})
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div>
              <label className="text-sm font-medium mb-2 block">Category *</label>
              <Select value={formData.category_id} onValueChange={(val) => handleInputChange("category_id", val)}>
                <SelectTrigger data-testid="select-category">
                  <SelectValue placeholder="Select category" />
                </SelectTrigger>
                <SelectContent>
                  {categories.map((category) => (
                    <SelectItem key={category.id} value={category.id}>
                      {category.name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div>
              <label className="text-sm font-medium mb-2 block">Importance *</label>
              <Select value={formData.importance} onValueChange={(val) => handleInputChange("importance", val)}>
                <SelectTrigger data-testid="select-importance">
                  <SelectValue placeholder="Select importance" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="High">High</SelectItem>
                  <SelectItem value="Medium">Medium</SelectItem>
                  <SelectItem value="Low">Low</SelectItem>
                </SelectContent>
              </Select>
            </div>
          </div>

          <div className="flex gap-3">
            <Button
              onClick={editingId ? handleUpdate : handleAdd}
              disabled={!isFormValid()}
              className="h-10 px-6 rounded-full"
              data-testid="submit-button"
            >
              <Save className="h-4 w-4 mr-2" />
              {editingId ? "Update" : "Add"}
            </Button>
            <Button
              variant="outline"
              onClick={resetForm}
              className="h-10 px-6 rounded-full"
              data-testid="cancel-button"
            >
              Cancel
            </Button>
          </div>
        </Card>
      )}

      {/* Affairs List */}
      <div>
        <h2 className="text-2xl font-semibold mb-4">All Current Affairs ({affairs.length})</h2>
        {affairs.length === 0 ? (
          <div className="text-center py-12">
            <p className="text-muted-foreground">No current affairs found. Add your first one!</p>
          </div>
        ) : (
          <div className="space-y-4" data-testid="affairs-list">
            {affairs.map((affair) => (
              <Card key={affair.id} className="p-6" data-testid={`affair-item-${affair.id}`}>
                <div className="flex items-start justify-between gap-4">
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-2">
                      <ImportanceTag importance={affair.importance} />
                      <span className="text-xs text-muted-foreground font-mono">
                        {affair.date} | {affair.category_name} | {affair.region_name}
                      </span>
                    </div>
                    <h3 className="text-lg font-semibold mb-2">{affair.title}</h3>
                    <p className="text-sm text-muted-foreground line-clamp-2">{affair.short_description}</p>
                  </div>
                  <div className="flex gap-2">
                    <Button
                      variant="outline"
                      size="icon"
                      onClick={() => handleEdit(affair)}
                      data-testid={`edit-${affair.id}`}
                    >
                      <Edit className="h-4 w-4" />
                    </Button>
                    <Button
                      variant="outline"
                      size="icon"
                      onClick={() => handleDelete(affair.id)}
                      className="text-red-600 hover:text-red-700"
                      data-testid={`delete-${affair.id}`}
                    >
                      <Trash2 className="h-4 w-4" />
                    </Button>
                  </div>
                </div>
              </Card>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}