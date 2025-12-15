import React from "react";
import {
  Drawer,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Divider,
  Toolbar,
} from "@mui/material";
import {
  Home as HomeIcon,
  School as SchoolIcon,
  Person as PersonIcon,
} from "@mui/icons-material";
import { Link as RouterLink, useLocation } from "react-router-dom";

function Sidenav({ open, onClose }) {
  const isAuthenticated = !!localStorage.getItem("access_token");
  const location = useLocation();

  const menuItems = [
    { text: "Home", icon: <HomeIcon />, path: "/", alwaysShow: true },
    {
      text: "Courses",
      icon: <SchoolIcon />,
      path: "/courses",
      alwaysShow: true,
    },
    {
      text: "Profile",
      icon: <PersonIcon />,
      path: "/profile",
      alwaysShow: isAuthenticated,
    },
  ];

  return (
    <Drawer
      variant="temporary"
      open={open}
      onClose={onClose}
      sx={{
        width: 240,
        flexShrink: 0,
        display: { xs: "block", sm: "none" }, 
        [`& .MuiDrawer-paper`]: {
          width: 240,
          boxSizing: "border-box",
        },
      }}
    >
      <Toolbar />
      <Divider sx={{ bgcolor: "background.default" }} />
      <List>
        {menuItems.map(
          (item) =>
            item.alwaysShow && (
              <ListItem
                button
                component={RouterLink}
                to={item.path}
                key={item.text}
                onClick={onClose}
                sx={{
                  bgcolor:
                    location.pathname === item.path
                      ? "action.selected"
                      : "transparent",
                  "&:hover": {
                    bgcolor: "action.hover",
                  },
                }}
              >
                <ListItemIcon
                  sx={{
                    color:
                      location.pathname === item.path
                        ? "accent.main"
                        : "text.secondary",
                  }}
                >
                  {item.icon}
                </ListItemIcon>
                <ListItemText
                  primary={item.text}
                  primaryTypographyProps={{
                    sx: {
                      fontWeight:
                        location.pathname === item.path ? "bold" : "normal",
                      color: "text.primary",
                    },
                  }}
                />
              </ListItem>
            )
        )}
      </List>
    </Drawer>
  );
}

export default Sidenav;
